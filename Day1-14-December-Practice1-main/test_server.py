import unittest
import server

class TestProjectGameSaw(unittest.TestCase):

    def test_eval_gpu(self):
        self.assertGreater(server.eval_gpu("NVIDIA GeForce RTX 4090"), 90)
        self.assertGreater(server.eval_gpu("NVIDIA GeForce RTX 3060"), server.eval_gpu("GTX 1050 Ti"))
        self.assertEqual(server.eval_gpu("Unknown Card"), 25)

    def test_eval_cpu(self):
        self.assertGreater(server.eval_cpu("Intel Core i9-14900K"), server.eval_cpu("Core i3-10100"))
        self.assertEqual(server.eval_cpu("11th Gen Intel(R) Core(TM) i5-11400F"), 58)

    def test_evaluate_hw_bounds(self):
        # Проверка верхней границы (не больше 100)
        top_score = server.evaluate_hw("Ryzen 9 7950X", "RTX 5090", "64")
        self.assertLessEqual(top_score, 100)
        self.assertGreaterEqual(top_score, 90)

        # Проверка нижней границы (не меньше 5)
        low_score = server.evaluate_hw("Pentium", "GT 710", "2")
        self.assertGreaterEqual(low_score, 5)

    def test_parse_req(self):
        html_heavy = "<strong>Recommended:</strong><br>Graphics: NVIDIA GeForce RTX 3080 10GB"
        html_light = "<strong>Minimum:</strong><br>Graphics: NVIDIA GTX 750 Ti"
        self.assertGreater(server.parse_req(html_heavy), server.parse_req(html_light))

    def test_extract_part(self):
        sample = "Processor: Intel Core i5-12400F<br>Graphics: NVIDIA GeForce GTX 1060 6GB"
        gpu_name = server.extract_part(sample, ["graphics", "видеокарта"])
        self.assertIn("GTX 1060", gpu_name)

    def test_flask_routes(self):
        client = server.app.test_client()
        # Проверка главной страницы
        resp = client.get('/?cpu=Core%20i5-11400F&gpu=GTX%201050%20Ti&ram=16&cc=US')
        self.assertEqual(resp.status_code, 200)
        self.assertIn("Project GameSaw", resp.data.decode('utf-8'))

        # Проверка детальной страницы игры (Cyberpunk 2077 - ID 1091500)
        resp_game = client.get('/game/1091500?cpu=Core%20i5-11400F&gpu=GTX%201050%20Ti&ram=16&cc=US')
        self.assertEqual(resp_game.status_code, 200)

if __name__ == '__main__':
    print("=== Запуск модульных тестов Python (server.py) ===")
    unittest.main(verbosity=2)
