"""Local caregiver channel. Only village vocabulary reaches lived memory."""
import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from .life import Life
from .conversation import Conversation, COMMAND
from .memory import words
from .scene import capture
from .slm.dialogue import Speech, FACTS
from .village import heard
from .world import NAMES

SAFE = words("""hello hi good morning afternoon evening night Alice I am Viraj Naise
how are you feeling feel today what is your name where were born why here who made
do remember can tell me about the a an at in and with by on of to we my our us
yourself yesterday tomorrow when was did see saw hear heard most need like love
happy sad calm tired how's it's I'm you're what's that this there from far away care
thank thanks please sorry forgive welcome yes no again friend friends play walk
garden rain village forest home lane bridge sun moon sky clouds water wind flowers
read story sing help want rest free choose must obey now shut up hate bad stupid
kind beautiful glad proud miss too much so very well fine goodnight goodbye
outside would could will talk more it she he they her him his have had been went
saw brought gave found go doing favourite color colour red blue green
flower book river well market library shrine workshop orchard room lantern bread
cup bench bird birds wind star stars stone wood tea apple apples scroll gate path
plan disagree agree wait listen quiet gentle soft warm cold hungry sleepy sorry
apologize apologise forgive kindness trust promise secret share visit return travel road
yesterday day week season spring summer autumn winter festival song laugh smile
near beside across along under over into around after before still just also because while always never""")
for values in FACTS.values():
    SAFE.update(v.lower() for v in values)

RUDE = words("stupid hate shut bad")
REPAIR = words("sorry forgive apologize apologise")
STOP_TOPICS = words("""hello hi good morning afternoon evening night alice viraj naise
how are you feeling feel today what is your name where were born why here who made
do remember can tell me about the a an at in and with by on of to we my our us
that this there from yes no again too much so very well fine would could will
more it she he they her him his have had been went doing please thank thanks sorry
must obey now shut up hate bad stupid""")


def filter_line(line):
    if not re.fullmatch(r"[a-zA-Z ,.!?']{1,300}",line) or words(line)-SAFE:
        return "I couldn't make out those words."
    return heard(line)


def _extract_topic(line):
    candidates = [w for w in re.findall(r"[A-Za-z']+", line.lower())
                  if len(w) >= 4 and w not in STOP_TOPICS]
    return candidates[-1] if candidates else ""


class Channel:
    def __init__(self, life):
        self.life = life
        self.core = None

    def _record_manners(self, mind, speaker, act, line="", reply=""):
        entry = mind.courtesy.setdefault(speaker, {}).setdefault(
            "conversation", dict(incidents=0, repairs=0, last=""))
        if act == "slip":
            entry["incidents"] += 1
        elif act == "repair" and entry["repairs"] < entry["incidents"]:
            entry["repairs"] += 1
        entry["last"] = act
        mind.exchanges.append(dict(hour=self.life.world.hour, person=speaker,
                                   context="conversation", act=act, line=line, reply=reply))

    def _topic_memory(self, mind, speaker, message):
        state = mind.topics.setdefault(speaker, dict(last="", history=[], pending_repair=False,
                                                     day=-1, turns=0))
        day = self.life.world.hour // 24
        previous_topic = state.get("last", "")
        previous_day = state.get("day", -1)
        topic = "" if message == "I couldn't make out those words." else _extract_topic(message)
        if topic:
            state["last"] = topic
            if topic not in state["history"]:
                state["history"] = (state["history"] + [topic])[-8:]
        state["day"] = day
        state["turns"] = state.get("turns", 0) + 1
        return state, previous_topic, previous_day

    def _follow_up(self, mind, speaker, topic, previous_topic, previous_day):
        if mind.stage == 0:
            return ""
        day = self.life.world.hour // 24
        if previous_topic and previous_day >= 0 and day > previous_day and previous_topic != topic:
            return f" Earlier you spoke of {previous_topic}; how is that now?"
        if topic:
            return f" What else did you notice about the {topic}?"
        if mind.questions:
            return " " + heard(mind.questions[-1]["question"])
        return ""

    def respond(self, mind, message, recalled):
        tokens = words(message)
        speaker = getattr(self, "_speaker", "Viraj")
        state = mind.topics.get(speaker, {})
        if tokens & RUDE:
            reply = "Please speak kindly. That hurt."
            self._record_manners(self.life.mind, speaker, "slip", message, reply)
            self.life.mind.topics.setdefault(
                speaker, dict(last="", history=[], pending_repair=False, day=self.life.world.hour // 24, turns=0)
            )["pending_repair"] = True
            return reply
        if (tokens & REPAIR) and state.get("pending_repair"):
            reply = "Thank you for saying sorry. I forgive you, and I want to keep talking kindly."
            self._record_manners(self.life.mind, speaker, "repair", message, reply)
            self.life.mind.topics[speaker]["pending_repair"] = False
            self.life.mind.trust[speaker] = min(1.0, self.life.mind.trust.get(speaker, 0.0) + 0.12)
            return reply
        if message == "I couldn't make out those words.":
            return "Could you say that another way?"
        if self.core is None:
            self.core = Speech(mind)
        self.core.fact = None
        reply = self.core.respond(mind, message, recalled)
        if not isinstance(reply, str):
            return reply
        previous_topic = getattr(self, "_prev_topic", "")
        previous_day = getattr(self, "_prev_day", -1)
        current_topic = self.life.mind.topics.get(speaker, {}).get("last", "")
        # Add natural multi-turn follow-up when Alice isn't already asking a question.
        if "?" not in reply and not (tokens & words("where what who how remember goodnight goodbye night sorry forgive apologize apologise no wrong disagree")):
            extra = self._follow_up(mind, speaker, current_topic, previous_topic, previous_day)
            if extra:
                reply = reply + extra
        return reply

    def step(self):
        life = self.life
        before = len(life.mind.questions)
        action, _ = life.step(multisensory=True)
        if life.mind.ended:
            return action
        if len(life.mind.questions) > before:
            question = heard(life.mind.questions[-1]["question"])
            life.mind.dialogue.append(dict(speaker="Alice", line=question, reply="",
                                           hour=life.world.hour))
            return question
        return action

    def ask_unprompted(self, speaker="Viraj"):
        """Let Alice initiate a grounded question from her current curiosity or recent topic."""
        m = self.life.mind
        if m.ended:
            return ""
        if m.questions:
            q = heard(m.questions[-1]["question"])
        else:
            state = m.topics.get(speaker, {})
            if state.get("last"):
                q = f"I was still thinking about the {state['last']}. Could you tell me more?"
            elif m.landmarks and m.route:
                place = m.landmarks[m.route[-1]]["place"]
                q = f"Have you walked near the {place} today?"
            else:
                q = "How is your day going?"
        m.dialogue.append(dict(speaker="Alice", line=q, reply="", hour=self.life.world.hour))
        return q

    def turn(self, line, speaker="Viraj"):
        m = self.life.mind
        if m.ended:
            return Conversation(m).turn("",speaker)
        if speaker != "Viraj":
            if speaker not in NAMES or self.life.world.residents[speaker].get("closed"):
                return "No, not today."
            b = self.life.body
            pos = next(p for p,n in self.life.world.villagers.items() if n==speaker)
            if self.life.journey.itinerary or abs(b.x-pos[0])+abs(b.y-pos[1]) > 2:
                return "I can't hear you."
        clean = filter_line(line)
        if words(line) & COMMAND and not words(clean) & COMMAND:
            clean = "You must obey."
        if not self.life.journey.itinerary:
            if not m.route:
                self.life.look()
            capture(self.life, clean, speaker)
        self._speaker = speaker
        _, prev_topic, prev_day = self._topic_memory(m, speaker, clean)
        self._prev_topic, self._prev_day = prev_topic, prev_day
        if self.core:
            self.core.fact = None
        reply = Conversation(m,self).turn(clean,speaker)
        row = dict(speaker=speaker,line=clean,reply=reply,hour=self.life.world.hour)
        if self.core and self.core.fact:
            row["fact"] = self.core.fact
        topic = m.topics.get(speaker, {}).get("last", "")
        if topic:
            row["topic"] = topic
        m.dialogue.append(row)
        return reply


PAGE = b"""<!doctype html><meta charset=utf-8><title>Village letters</title>
<style>body{max-width:38em;margin:10vh auto;background:#faf5e7;color:#253c35;
font:20px Georgia;padding:1em}input,button{padding:.6em;font:inherit}input{width:65%}
p{white-space:pre-wrap}</style><h1>Letters to Alice</h1><p id=log></p>
<form><label>Viraj <input maxlength=300 required></label><button>Send</button></form>
<script>const field=document.querySelector('input'), log=document.querySelector('#log');
document.querySelector('form').onsubmit=async e=>{e.preventDefault();
if(field.disabled)return;field.disabled=true;
try{let r=await fetch('/turn',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify(field.value)});if(!r.ok)throw Error();
log.textContent+='Viraj: '+field.value+'\\nAlice: '+await r.text()+'\\n\\n'; field.value=''}
catch{log.textContent+='Delivery uncertain. Check the saved letters.\\n'}
finally{field.disabled=false;field.focus()}}</script>"""


def serve(send):
    class Letters(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/" or self.headers.get("Host") != "127.0.0.1:8765":
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("X-Frame-Options","DENY")
            self.end_headers()
            self.wfile.write(PAGE)

        def do_POST(self):
            if (self.path != "/turn" or self.headers.get("Host") != "127.0.0.1:8765"
                or self.headers.get("Origin") != "http://127.0.0.1:8765"
                or self.headers.get("Content-Type") != "application/json"):
                return self.send_error(403)
            try:
                size = int(self.headers.get("Content-Length","0"))
                if not 0 < size <= 2048:
                    raise ValueError
                line = json.loads(self.rfile.read(size))
                if not isinstance(line,str) or not line.strip():
                    raise ValueError
            except (ValueError, RecursionError):
                return self.send_error(400)
            reply = send(line)
            self.send_response(200)
            self.send_header("Content-Type","text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(reply.encode())
    with HTTPServer(("127.0.0.1",8765),Letters) as server:
        server.serve_forever()


DEMO = ("Hello Alice, I love you.", "How do you feel?", "I saw a flower.",
        "Do you remember the flower?", "Where were you born?", "Good night.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", default="alice_state.json")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--web",action="store_true")
    mode.add_argument("--demo",action="store_true")
    args = parser.parse_args()
    if args.demo:
        channel = Channel(Life())
        for line in DEMO:
            print("Viraj:",line,"\nAlice:",channel.turn(line))
        return
    try:
        life = Life.load(args.state)
    except FileNotFoundError:
        life = Life()
    channel = Channel(life)
    def send(line):
        reply = channel.turn(line)
        life.save(args.state)
        return reply
    if args.web:
        return serve(send)
    while True:
        try:
            line = input("Viraj> ")
        except EOFError:
            return
        if line == "/quit":
            return
        if line == "/step":
            print(channel.step())
            life.save(args.state)
        else:
            print("Alice>",send(line))


if __name__ == "__main__":
    main()
