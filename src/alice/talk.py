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
saw brought gave found go doing favourite color colour red blue green""")
for values in FACTS.values():
    SAFE.update(v.lower() for v in values)


def filter_line(line):
    if not re.fullmatch(r"[a-zA-Z ,.!?']{1,300}",line) or words(line)-SAFE:
        return "I couldn't make out those words."
    return heard(line)


class Channel:
    def __init__(self, life):
        self.life = life
        self.core = None

    def respond(self, mind, message, recalled):
        if words(message) & {"stupid","hate"}:
            return "Please speak kindly. That hurt."
        if message == "I couldn't make out those words.":
            return "Could you say that another way?"
        if self.core is None:
            self.core = Speech(mind)
        self.core.fact = None
        return self.core.respond(mind,message,recalled)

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
        if self.core:
            self.core.fact = None
        reply = Conversation(m,self).turn(clean,speaker)
        row = dict(speaker=speaker,line=clean,reply=reply,hour=self.life.world.hour)
        if self.core and self.core.fact:
            row["fact"] = self.core.fact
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
