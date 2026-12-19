import unittest
from modules.document_engine import split_pages_into_chunks, split_text_into_chunks
from modules.rag_engine import retrieve

class CoreTests(unittest.TestCase):
    def test_chunk_metadata_and_overlap(self):
        chunks = split_pages_into_chunks([{"page": 3, "text": "أ" * 1500}], "sample.pdf", size=500, overlap=50)
        self.assertGreaterEqual(len(chunks), 3)
        self.assertEqual(chunks[0]["source"], "sample.pdf")
        self.assertEqual(chunks[0]["page"], 3)

    def test_empty_text(self):
        self.assertEqual(split_text_into_chunks("   ", "empty.txt"), [])

    def test_keyword_fallback(self):
        chunks = [
            {"text": "الشبكات تنقل البيانات بين الحواسيب", "source": "net.txt", "page": 1},
            {"text": "النبات يحتاج إلى الماء والضوء", "source": "bio.txt", "page": 2},
        ]
        results, method = retrieve("الشبكات والبيانات", chunks, prefer_semantic=False)
        self.assertEqual(results[0]["source"], "net.txt")
        self.assertIn("الكلمات", method)

if __name__ == "__main__":
    unittest.main()
