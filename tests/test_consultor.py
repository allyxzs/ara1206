import json, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from consultor_atendimento.core import DEMO, diagnose, grafico_svg
from consultor_atendimento.web import route

class Core(unittest.TestCase):
    def test_demo_summary(self):
        r = diagnose(DEMO)
        self.assertEqual(r["summary"]["queues"], 4)
        self.assertEqual(r["summary"]["overloaded"], 2)  # Billing 105%, Retention 120%
        self.assertEqual(r["summary"]["avg_abandon_pct"], 10.0)
    def test_utilization_math(self):
        r = diagnose({"queues": [{"name": "Q", "arrivals_per_hour": 30, "agents": 5,
            "avg_handle_min": 10, "abandon_pct": 0, "avg_wait_min": 0, "reopen_pct": 0}]})
        self.assertEqual(r["items"][0]["value"], 100.0)
    def test_worst_first_with_recommendations(self):
        r = diagnose(DEMO)
        self.assertIn(r["items"][0]["title"], ("Billing", "Retention"))
        self.assertEqual(r["items"][0]["level"], "critical")
        self.assertIn("add_capacity_or_deflect_demand", r["items"][0]["recommendations"])
        sales = [i for i in r["items"] if i["title"] == "Sales"][0]
        self.assertEqual(sales["recommendations"], ["healthy_keep_monitoring"])
    def test_invalid(self):
        with self.assertRaises(ValueError): diagnose({"queues": []})
        with self.assertRaises(ValueError):
            diagnose({"queues": [{"name": "Q", "arrivals_per_hour": 1, "agents": 0,
                "avg_handle_min": 5, "abandon_pct": 0, "avg_wait_min": 0, "reopen_pct": 0}]})
    def test_grafico_deterministic(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertTrue(grafico_svg().startswith("<svg"))

class Web(unittest.TestCase):
    def test_health_demo_post_404(self):
        code, _, body = route("GET", "/api/health")
        self.assertEqual((code, json.loads(body)), (200, {"ok": True, "agente": "ara1206", "porta": 12060}))
        code, _, body = route("GET", "/api/demo")
        self.assertEqual(json.loads(body)["summary"]["queues"], 4)
        code, _, _ = route("POST", "/api/diagnose", json.dumps(DEMO).encode())
        self.assertEqual(code, 200)
        code, _, _ = route("POST", "/api/diagnose", b"{}")
        self.assertEqual(code, 400)
        self.assertEqual(route("GET", "/nope")[0], 404)
        self.assertIn(b"ARA 1206", route("GET", "/")[2])

class I18n(unittest.TestCase):
    def test_dictionaries_parity_and_selector(self):
        html = (ROOT / "web" / "page.html").read_text(encoding="utf-8")
        data = json.loads(re.search(r'id="i18n-data"[^>]*>(.*?)</script>', html, re.S).group(1))
        self.assertEqual(sorted(data), ["en", "es", "pt"])
        self.assertEqual(sorted(data["pt"]), sorted(data["en"]))
        self.assertEqual(sorted(data["es"]), sorted(data["en"]))
        for lang in data.values():
            self.assertTrue(all(isinstance(v, str) and v.strip() for v in lang.values()))
        for l in ("en", "pt", "es"): self.assertIn(f'data-lang="{l}"', html)
        self.assertIn('localStorage.getItem("ara1206-lang") || "en"', html)
        self.assertIn('localStorage.setItem("ara1206-lang"', html)
        self.assertIn('<html lang="en">', html)
        self.assertIsNone(re.search(r"https?://(?!127\.0\.0\.1)", html))
    def test_readmes_link_each_other(self):
        for f in ("README.md", "README.pt-BR.md", "README.es.md"):
            text = (ROOT / f).read_text(encoding="utf-8")
            for other in ("README.md", "README.pt-BR.md", "README.es.md"):
                if other != f: self.assertIn(other, text[:400])
            self.assertIn("assets/demo.gif", text)
            self.assertIn("127.0.0.1:12060", text)

if __name__ == "__main__":
    unittest.main()
