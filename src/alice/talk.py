"""Local caregiver channel. Only village vocabulary reaches lived memory."""
import argparse
from copy import deepcopy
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
from .observe import snapshot as observe_snapshot, format_observation
from .voice import VoiceIO, append_transcript
from .loop import EmbodimentLoop
from .touch import TouchEvent
from .render25d import render_25d_frame, render_25d_svg
from .thinking import ThinkingEngine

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
    def __init__(self, life, transcript_path=None, voice=None, live=False):
        self.life = life
        self.core = None
        self.transcript_path = transcript_path
        self.voice = voice
        self.thinker = ThinkingEngine()
        self.embodiment = EmbodimentLoop(life.world, life.body, life.mind.affect, mind=life.mind)
        if live:
            self.start_live()

    def start_live(self, tick_ms=20):
        """Start the continuous background embodiment loop."""
        self.embodiment.start_live(tick_ms=tick_ms)

    def stop_live(self):
        """Stop the continuous background embodiment loop cleanly."""
        self.embodiment.stop_live()

    def observe(self):
        """Read-only caregiver snapshot that never mutates Alice."""
        return observe_snapshot(self.life)

    def _view_25d(self):
        w, b, m = self.life.world, self.life.body, self.life.mind
        pos = (b.x, b.y)
        facing = self.embodiment.gaze_angle
        mood = m.affect.label()
        holding = b.holding or (b.bag[-1] if b.bag else None)
        frame = render_25d_frame(w, pos=pos, facing=facing, mood=mood, holding=holding)
        svg = render_25d_svg(w, pos=pos, facing=facing, mood=mood, holding=holding)
        return dict(frame, svg=svg)

    def think(self, cue="", target_place=None, prompt=""):
        """Run Alice's text + visual thinking on a cue, place, or current state."""
        m = self.life.mind
        if m.ended:
            return self.thinker.think(m, prompt=prompt, cue=cue, target_place=target_place)
        if not m.route and not self.life.journey.itinerary:
            self.life.look()
        return self.thinker.think(
            m,
            prompt=prompt or cue or target_place or "",
            body=self.life.body,
            cue=cue,
            target_place=target_place,
        )

    def _current_thinking(self):
        m = self.life.mind
        if m.thoughts:
            return deepcopy(dict(count=len(m.thoughts), latest=m.thoughts[-1]))
        if m.ended:
            return dict(count=0, latest=None)
        text = self.embodiment.last_text_thought or self.thinker.think_text(m)
        visual = self.embodiment.last_visual_thought or self.thinker.imagine_place(m)
        return deepcopy(dict(
            count=0,
            latest=dict(
                time=m.clock or 0,
                stage=text.get("stage", m.stage),
                trigger="quiet",
                text=text,
                visual=visual,
            ),
        ))

    def live_state(self):
        """Detached caregiver snapshot including 2.5D view and live embodiment telemetry."""
        obs = self.observe()
        loop = self.embodiment
        obs["view_25d"] = self._view_25d()
        obs["thinking"] = self._current_thinking()
        obs["embodiment"] = dict(
            now_ms=loop.now_ms,
            gaze_angle=round(loop.gaze_angle, 1),
            attention=dict(loop.attention),
            current_plan=loop.current_plan,
            is_speaking=loop.is_speaking,
            interrupted=loop.interrupted,
            last_sight=list(loop.last_sight),
            last_sound=dict(loop.last_sound),
            touch_reactions=list(loop.touch_reactions[-4:]),
            spoken_tail=loop.spoken_text()[-160:],
            voice=self.voice.status() if self.voice is not None else None,
        )
        return obs

    def touch(self, source="Viraj", kind="touch", pressure=0.45, texture="warm",
              temperature=0.65, held_by="", damage_signal=0.0):
        """Deliver a tactile event into Alice's live loop, even mid-sentence."""
        clean_source = source if source in NAMES or source == "Viraj" else "hand"
        place = self.life.world.place((self.life.body.x, self.life.body.y))
        ev = TouchEvent(
            kind=kind,
            source=clean_source,
            place=place,
            pressure=float(pressure),
            texture=str(texture),
            temperature=float(temperature),
            damage_signal=float(damage_signal),
            held_by=held_by or (clean_source if kind == "held" else ""),
            time_ms=self.embodiment.now_ms,
        )
        self.embodiment.inject_touch(ev)
        if not (self.embodiment._thread and self.embodiment._thread.is_alive()):
            self.embodiment.run_for_ms(60, dt_ms=20)
        return dict(
            source=ev.source,
            kind=ev.kind,
            mid_sentence=bool(self.embodiment.touch_reactions and self.embodiment.touch_reactions[-1]["mid_sentence"]),
            attention=dict(self.embodiment.attention),
            mood=self.life.mind.affect.label(),
            spoken=self.embodiment.spoken_text()[-120:],
        )

    def hear_event(self, source="river", kind="noise", bearing_deg=35.0,
                   startle=False, words_text=""):
        """Deliver a live auditory event (direction, speech, startle) into Alice's loop."""
        payload = dict(
            source=str(source),
            kind=str(kind),
            bearing_deg=float(bearing_deg),
            startle=bool(startle),
            words=str(words_text),
            redirect_attention=True,
        )
        self.embodiment.inject_sound(payload)
        if not (self.embodiment._thread and self.embodiment._thread.is_alive()):
            self.embodiment.run_for_ms(60, dt_ms=20)
        return dict(
            source=payload["source"],
            kind=payload["kind"],
            gaze_angle=round(self.embodiment.gaze_angle, 1),
            attention=dict(self.embodiment.attention),
            interrupted=self.embodiment.interrupted,
            mood=self.life.mind.affect.label(),
        )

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
        current_topic = self.life.mind.topics.get(speaker, {}).get("last", "")
        self.thinker.think(
            self.life.mind,
            prompt=message,
            speaker=speaker,
            recalled=recalled,
            body=self.life.body,
            cue=current_topic,
        )
        reply = self.core.respond(mind, message, recalled)
        if not isinstance(reply, str):
            return reply
        previous_topic = getattr(self, "_prev_topic", "")
        previous_day = getattr(self, "_prev_day", -1)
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
        if self.transcript_path is not None:
            append_transcript(self.transcript_path, {
                "hour": self.life.world.hour,
                "speaker": speaker,
                "line": clean,
                "reply": reply,
                "mood": m.affect.label(),
                "stage": self.life.learning.get("stage", m.stage),
                "topic": topic,
            })
        if isinstance(reply, str) and reply:
            self.embodiment.start_speaking(reply)
            if not (self.embodiment._thread and self.embodiment._thread.is_alive()):
                self.embodiment.run_for_ms(120, dt_ms=20)
        if self.voice is not None and isinstance(reply, str):
            self.voice.speak(reply)
        return reply


PAGE = b"""<!doctype html><meta charset=utf-8><title>Village letters</title>
<style>body{max-width:68em;margin:3vh auto;background:#faf5e7;color:#253c35;
font:18px Georgia;padding:1em;display:grid;grid-template-columns:1.15fr 1fr;gap:1.5em}
@media(max-width:860px){body{grid-template-columns:1fr}}
input,button{padding:.5em;font:inherit}input{width:64%}
p,pre{white-space:pre-wrap}pre{background:#f2ead7;padding:.7em;border-radius:6px;font:12px monospace;overflow:auto}
.panel{border-left:1px solid #d5cab0;padding-left:1.2em}
.meta{font-size:14px;color:#556b62}.row{display:flex;flex-wrap:wrap;gap:.4em;margin:.5em 0}
#scene svg,#mindEye svg{width:100%;max-width:360px;height:auto;border-radius:8px;border:1px solid #d5cab0;background:#ece2cb}
.thought{background:#fff7e4;border:1px solid #dfc99b;border-radius:8px;padding:.7em;margin:.6em 0;font-size:15px}</style>
<section><h1>Letters to Alice</h1><p id=log></p>
<form><label>Viraj <input maxlength=300 required></label><button>Send</button>
<button type=button id=ask>Let Alice ask</button></form>
<div class=row><button type=button id=touchGentle>Gentle touch</button>
<button type=button id=touchHold>Hold hand</button>
<button type=button id=soundRiver>River sound</button>
<button type=button id=soundBird>Bird call</button>
<button type=button id=thinkBtn>Reflect &amp; picture</button></div></section>
<aside class=panel><h2>Caregiver live view <span class=meta>(read-only)</span></h2>
<button type=button id=refresh>Refresh live</button>
<p class=meta id=status></p><div id=scene></div><p class=meta id=live></p>
<div class=thought><strong>Inner thoughts (text + mind's eye)</strong><p id=thoughtText class=meta></p><div id=mindEye></div></div>
<pre id=view></pre><p class=meta id=rels></p></aside>
<script>const field=document.querySelector('input'), log=document.querySelector('#log'),
view=document.querySelector('#view'), status=document.querySelector('#status'),
rels=document.querySelector('#rels'), scene=document.querySelector('#scene'), live=document.querySelector('#live'),
thoughtText=document.querySelector('#thoughtText'), mindEye=document.querySelector('#mindEye');
async function refresh(){try{let r=await fetch('/live');if(!r.ok)r=await fetch('/observe');if(!r.ok)return;let d=await r.json();
status.textContent=d.stage.name+' | '+d.season+' | '+d.mood.label+' | '+d.view.location+' | '+d.soundscape.weather;
if(d.view_25d&&d.view_25d.svg)scene.innerHTML=d.view_25d.svg;
if(d.embodiment)live.textContent='gaze '+d.embodiment.gaze_angle+' deg | attention '+d.embodiment.attention.source+' ('+d.embodiment.attention.modality+') | plan: '+d.embodiment.current_plan;
if(d.thinking&&d.thinking.latest){const th=d.thinking.latest;
thoughtText.textContent=(th.text&&th.text.monologue?th.text.monologue:'')+(th.visual&&th.visual.caption?' - '+th.visual.caption:'');
if(th.visual&&th.visual.svg)mindEye.innerHTML=th.visual.svg;}
view.textContent=(d.view_25d&&d.view_25d.ascii)?d.view_25d.ascii:d.view.ascii;
rels.textContent=Object.entries(d.relationships).map(([k,v])=>k+': '+v.tier+' ('+v.trust.toFixed(2)+')').join(' | ');}catch{}}
async function postJson(path,body){let r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});return r.ok?r.json():null;}
document.querySelector('#refresh').onclick=refresh;
document.querySelector('#touchGentle').onclick=async()=>{let r=await postJson('/touch',{kind:'touch',source:'Viraj',texture:'warm'});if(r)log.textContent+='[Touch: '+r.kind+' -> mood '+r.mood+']\\n';refresh();};
document.querySelector('#touchHold').onclick=async()=>{let r=await postJson('/touch',{kind:'held',source:'Viraj',texture:'gentle'});if(r)log.textContent+='[Hold hand -> mood '+r.mood+']\\n';refresh();};
document.querySelector('#soundRiver').onclick=async()=>{let r=await postJson('/sound',{source:'river',kind:'noise',bearing_deg:35});if(r)log.textContent+='[Sound: river -> gaze '+r.gaze_angle+' deg]\\n';refresh();};
document.querySelector('#soundBird').onclick=async()=>{let r=await postJson('/sound',{source:'bird',kind:'noise',bearing_deg:-45});if(r)log.textContent+='[Sound: bird -> gaze '+r.gaze_angle+' deg]\\n';refresh();};
document.querySelector('#thinkBtn').onclick=async()=>{let r=await postJson('/think',{cue:field.value.trim()});if(r&&r.text&&r.text.monologue)log.textContent+='[Thought: '+r.text.monologue+']\\n';refresh();};
document.querySelector('#ask').onclick=async()=>{try{let r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:'""'});
if(r.ok){let q=await r.text();if(q)log.textContent+='Alice: '+q+'\\n\\n';refresh();}}catch{}};
document.querySelector('form').onsubmit=async e=>{e.preventDefault();
if(field.disabled)return;field.disabled=true;
try{let r=await fetch('/turn',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify(field.value)});if(!r.ok)throw Error();
log.textContent+='Viraj: '+field.value+'\\nAlice: '+await r.text()+'\\n\\n'; field.value='';refresh();}
catch{log.textContent+='Delivery uncertain. Check the saved letters.\\n'}
finally{field.disabled=false;field.focus()}};refresh();setInterval(refresh,2500);</script>"""


def serve(send, observe_fn=None, ask_fn=None, live_fn=None, touch_fn=None, sound_fn=None, think_fn=None):
    class Letters(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get("Host") != "127.0.0.1:8765":
                return self.send_error(404)
            if self.path == "/":
                self.send_response(200)
                self.send_header("Content-Type","text/html; charset=utf-8")
                self.send_header("X-Frame-Options","DENY")
                self.end_headers()
                self.wfile.write(PAGE)
                return
            if self.path == "/observe" and observe_fn is not None:
                self.send_response(200)
                self.send_header("Content-Type","application/json; charset=utf-8")
                self.send_header("X-Frame-Options","DENY")
                self.end_headers()
                self.wfile.write(json.dumps(observe_fn()).encode())
                return
            if self.path == "/live" and live_fn is not None:
                self.send_response(200)
                self.send_header("Content-Type","application/json; charset=utf-8")
                self.send_header("X-Frame-Options","DENY")
                self.end_headers()
                self.wfile.write(json.dumps(live_fn()).encode())
                return
            return self.send_error(404)

        def do_POST(self):
            if (self.headers.get("Host") != "127.0.0.1:8765"
                or self.headers.get("Origin") != "http://127.0.0.1:8765"
                or self.headers.get("Content-Type") != "application/json"):
                return self.send_error(403)
            if self.path == "/ask" and ask_fn is not None:
                reply = ask_fn()
                self.send_response(200)
                self.send_header("Content-Type","text/plain; charset=utf-8")
                self.end_headers()
                self.wfile.write(reply.encode())
                return
            if self.path == "/touch" and touch_fn is not None:
                try:
                    size = int(self.headers.get("Content-Length", "0"))
                    if not 0 < size <= 2048:
                        raise ValueError
                    data = json.loads(self.rfile.read(size))
                    if not isinstance(data, dict):
                        raise ValueError
                except (ValueError, RecursionError):
                    return self.send_error(400)
                res = touch_fn(data)
                self.send_response(200)
                self.send_header("Content-Type","application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps(res).encode())
                return
            if self.path == "/sound" and sound_fn is not None:
                try:
                    size = int(self.headers.get("Content-Length", "0"))
                    if not 0 < size <= 2048:
                        raise ValueError
                    data = json.loads(self.rfile.read(size))
                    if not isinstance(data, dict):
                        raise ValueError
                except (ValueError, RecursionError):
                    return self.send_error(400)
                res = sound_fn(data)
                self.send_response(200)
                self.send_header("Content-Type","application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps(res).encode())
                return
            if self.path == "/think" and think_fn is not None:
                try:
                    size = int(self.headers.get("Content-Length", "0"))
                    if not 0 < size <= 2048:
                        raise ValueError
                    data = json.loads(self.rfile.read(size))
                    if not isinstance(data, dict):
                        raise ValueError
                except (ValueError, RecursionError):
                    return self.send_error(400)
                res = think_fn(data)
                self.send_response(200)
                self.send_header("Content-Type","application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps(res).encode())
                return
            if self.path != "/turn":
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
    parser.add_argument("--transcript", default=None, help="optional JSONL transcript path")
    parser.add_argument("--voice", action="store_true", help="speak replies via local OS TTS when available")
    parser.add_argument("--live", action="store_true", help="run continuous background embodiment loop")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--web",action="store_true")
    mode.add_argument("--demo",action="store_true")
    args = parser.parse_args()
    voice = VoiceIO(enabled=args.voice) if args.voice else None
    if args.demo:
        channel = Channel(Life(), transcript_path=args.transcript, voice=voice, live=args.live)
        try:
            for line in DEMO:
                print("Viraj:",line,"\nAlice:",channel.turn(line))
            q = channel.ask_unprompted("Viraj")
            if q:
                print("Alice (asks):", q)
        finally:
            channel.stop_live()
        return
    try:
        life = Life.load(args.state)
    except FileNotFoundError:
        life = Life()
    channel = Channel(life, transcript_path=args.transcript, voice=voice, live=args.live)
    def send(line):
        reply = channel.turn(line)
        life.save(args.state)
        return reply
    def ask():
        q = channel.ask_unprompted("Viraj")
        life.save(args.state)
        return q
    def on_touch(data):
        res = channel.touch(
            source=data.get("source", "Viraj"),
            kind=data.get("kind", "touch"),
            texture=data.get("texture", "warm"),
        )
        life.save(args.state)
        return res
    def on_sound(data):
        res = channel.hear_event(
            source=data.get("source", "river"),
            kind=data.get("kind", "noise"),
            bearing_deg=data.get("bearing_deg", 35.0),
            startle=bool(data.get("startle", False)),
            words_text=data.get("words", ""),
        )
        life.save(args.state)
        return res
    def on_think(data):
        res = channel.think(
            cue=str(data.get("cue", "")),
            target_place=data.get("target_place"),
            prompt=str(data.get("prompt", "")),
        )
        life.save(args.state)
        return res
    try:
        if args.web:
            return serve(send, observe_fn=channel.observe, ask_fn=ask,
                         live_fn=channel.live_state, touch_fn=on_touch,
                         sound_fn=on_sound, think_fn=on_think)
        print("Alice caregiver channel • /observe /view25d /think /touch /sound /ask /step /listen /help /quit")
        while True:
            try:
                line = input("Viraj> ")
            except EOFError:
                return
            if line == "/quit":
                return
            if line == "/help":
                print("/observe /view25d /think [cue] /touch /sound /ask /step /listen <wav> /quit")
            elif line == "/observe":
                print(format_observation(channel.observe()))
            elif line == "/view25d":
                print(channel.live_state()["view_25d"]["ascii"])
            elif line == "/think" or line.startswith("/think "):
                cue = line[6:].strip()
                res = on_think({"cue": cue})
                if res["text"]["bypassed"]:
                    print("Conversation closed.")
                else:
                    print("Thought>", res["text"]["monologue"])
                    if res["visual"]:
                        print(res["visual"]["caption"])
                        print(res["visual"]["ascii"])
            elif line == "/touch":
                print(on_touch({"kind": "touch", "source": "Viraj"}))
            elif line == "/sound":
                print(on_sound({"source": "river", "kind": "noise", "bearing_deg": 35.0}))
            elif line.startswith("/listen "):
                wav = line[8:].strip()
                io = voice or VoiceIO(enabled=True)
                heard_audio = io.listen_audio(wav, input_fn=lambda _: "")
                if heard_audio["text"]:
                    print(f"[{heard_audio['source']}] {heard_audio['text']}")
                    print("Alice>", send(heard_audio["text"]))
                else:
                    print("No speech detected.")
            elif line == "/ask":
                print("Alice>", ask())
            elif line == "/step":
                print(channel.step())
                life.save(args.state)
            else:
                print("Alice>",send(line))
    finally:
        channel.stop_live()


if __name__ == "__main__":
    main()
