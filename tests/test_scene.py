import unittest
from src.alice.life import Life
from src.alice.scene import locate, capture, recall, recognise, view, visit, route
from src.alice.slm.acoustic import hear, sound


class Scene(unittest.TestCase):
    def test_vision(self):
        w = Life().world
        gallery = {}
        for angle in (0, 18, -18):
            self.assertIn("market", recognise(view(w,(5,5),angle),gallery,angle==0))
        self.assertNotIn("market",recognise(view(w,(2,5),0),gallery))
        w.hour = 23
        self.assertNotIn("market",recognise(view(w,(4,5),0),gallery))

    def test_route(self):
        w = Life().world
        chart = {}
        for p in ((4,5),(4,6),(5,6),(6,5),(7,5),(5,5)):
            visit(chart,w,p)
        self.assertFalse(route(chart,(4,5),(7,5),[(6,5)]))
        self.assertEqual(len(route(chart,(4,5),(7,5))),4)
        self.assertEqual(len(route(chart,(4,5),(5,6),[(5,5)])),3)
        w.ford = True
        for p in ((5,7),(6,7),(7,7),(7,6)):
            visit(chart,w,p)
        detour = route(chart,(4,5),(7,5),[(6,5)])
        self.assertIn((6,7),detour)
        self.assertEqual(len(route(chart,(4,5),(7,5))),4)

    def test_listen(self):
        for who in ("Mira","Sol"):
            a = hear(sound(who,-3,4))
            self.assertEqual((a["voice"],a["distance"],a["lateral"]),(who,5,-.6))
        life = Life()
        e = capture(life,"Good morning","Mira")
        self.assertEqual(locate(life.mind,view(life.world,(0,0),0)),(0,0))
        self.assertTrue(hear(sound("Sol",0,0))["startle"])
        for cue in ("room","Mira","morning","garden"):
            self.assertEqual(recall(life.mind,cue),[e])

    def test_hourly(self):
        life = Life()
        life.body.x = 2
        life.step("talk",multisensory=True)
        event = life.mind.encounters[-1]
        self.assertEqual(event["audio"]["voice"],"Mira")
        self.assertEqual(event["words"],life.mind.exchanges[-1]["reply"])

    def test_frozen_gallery(self):
        w = Life().world
        frame = view(w,(0,0),0)
        gallery = {}
        recognise(frame,gallery,True)
        anonymous = [[(d,rgb,None) for d,rgb,_ in row] for row in frame]
        seen = recognise(anonymous,gallery)
        self.assertIn("Mira",seen)
        self.assertIn("flower",seen)
        self.assertNotIn("market",seen)
