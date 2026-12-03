
import unittest
from unittest.mock import patch

from roma.graph import run_roma
from roma.config import FAST_MODEL, ADVANCED_MODEL


def mock_response(text, model):
    """Simula uma resposta da API para testes."""

    return {
        "text": text,
        "model": model,
        "input_tokens": 10,
        "output_tokens": 5,
        "total_tokens": 15,
        "elapsed_seconds": 0.1,
    }


class TestRomaGraph(unittest.TestCase):

    @patch("roma.nodes.execute_chain")
    def test_fast_strategy(self, mock):

        mock.side_effect = [
            mock_response("Resposta simples.", FAST_MODEL),
            mock_response("APROVADA", FAST_MODEL),
        ]

        result = run_roma("Pergunta simples", "fast")

        self.assertEqual(result["used_model"], FAST_MODEL)
        self.assertEqual(result["api_calls"], 2)
        self.assertEqual(result["evaluation"], "APROVADA")
        self.assertFalse(result["fallback_used"])
        self.assertEqual(result["total_tokens"], 30)

    @patch("roma.nodes.execute_chain")
    def test_automatic_simple(self, mock):

        mock.side_effect = [
            mock_response("SIMPLES", FAST_MODEL),
            mock_response("Brasília.", FAST_MODEL),
            mock_response("APROVADA", FAST_MODEL),
        ]

        result = run_roma("Capital do Brasil?", "automatic")

        self.assertEqual(result["complexity"], "SIMPLES")
        self.assertEqual(result["used_model"], FAST_MODEL)
        self.assertEqual(result["api_calls"], 3)

    @patch("roma.nodes.execute_chain")
    def test_automatic_complex(self, mock):

        mock.side_effect = [
            mock_response("COMPLEXA", FAST_MODEL),
            mock_response("Resposta técnica.", ADVANCED_MODEL),
            mock_response("APROVADA", FAST_MODEL),
        ]

        result = run_roma("Análise complexa", "automatic")

        self.assertEqual(result["complexity"], "COMPLEXA")
        self.assertEqual(result["used_model"], ADVANCED_MODEL)
        self.assertIn(
            "generate_advanced",
            result["execution_path"],
        )

    @patch("roma.nodes.execute_chain")
    def test_detailed_strategy(self, mock):

        mock.side_effect = [
            mock_response("Resposta detalhada.", ADVANCED_MODEL),
            mock_response("APROVADA", FAST_MODEL),
        ]

        result = run_roma("Análise técnica", "detailed")

        self.assertEqual(result["used_model"], ADVANCED_MODEL)
        self.assertFalse(result["fallback_used"])

    @patch("roma.nodes.execute_chain")
    def test_fallback(self, mock):

        mock.side_effect = [
            RuntimeError("503 UNAVAILABLE"),
            mock_response("Resposta alternativa.", FAST_MODEL),
            mock_response("APROVADA", FAST_MODEL),
        ]

        result = run_roma("Pergunta complexa", "detailed")

        self.assertTrue(result["fallback_used"])
        self.assertEqual(
            result["selected_model"],
            ADVANCED_MODEL,
        )
        self.assertEqual(result["used_model"], FAST_MODEL)
        self.assertEqual(result["api_calls"], 3)
        self.assertEqual(result["error"], "")
        self.assertIn("fallback", result["execution_path"])

    @patch("roma.nodes.execute_chain")
    def test_both_models_fail(self, mock):

        mock.side_effect = [
            RuntimeError("Modelo avançado indisponível"),
            RuntimeError("Modelo leve indisponível"),
        ]

        result = run_roma("Pergunta complexa", "detailed")

        self.assertTrue(result["fallback_used"])
        self.assertTrue(result["error"])
        self.assertEqual(result["api_calls"], 2)
        self.assertEqual(
            result["execution_path"][-1],
            "finalize",
        )

    @patch("roma.nodes.execute_chain")
    def test_revision(self, mock):

        mock.side_effect = [
            mock_response("Resposta inicial.", FAST_MODEL),
            mock_response("REVISAR", FAST_MODEL),
            mock_response("Resposta melhorada.", FAST_MODEL),
            mock_response("APROVADA", FAST_MODEL),
        ]

        result = run_roma("Pergunta", "fast")

        self.assertEqual(result["revisions"], 1)
        self.assertEqual(
            result["answer"],
            "Resposta melhorada.",
        )
        self.assertEqual(result["evaluation"], "APROVADA")
        self.assertEqual(result["api_calls"], 4)
        self.assertIn(
            "revise_answer",
            result["execution_path"],
        )

    @patch("roma.nodes.execute_chain")
    def test_revision_limit(self, mock):

        mock.side_effect = [
            mock_response("Resposta inicial.", FAST_MODEL),
            mock_response("REVISAR", FAST_MODEL),
            mock_response("Resposta revisada.", FAST_MODEL),
            mock_response("REVISAR", FAST_MODEL),
        ]

        result = run_roma("Pergunta", "fast")

        self.assertEqual(result["revisions"], 1)
        self.assertEqual(result["api_calls"], 4)
        self.assertEqual(
            result["execution_path"][-1],
            "finalize",
        )

    @patch("roma.nodes.execute_chain")
    def test_classification_failure(self, mock):

        mock.side_effect = [
            RuntimeError("Falha na classificação"),
            mock_response("Resposta.", FAST_MODEL),
            mock_response("APROVADA", FAST_MODEL),
        ]

        result = run_roma("Pergunta", "automatic")

        self.assertEqual(result["complexity"], "SIMPLES")
        self.assertEqual(result["used_model"], FAST_MODEL)
        self.assertTrue(result["warnings"])

    @patch("roma.nodes.execute_chain")
    def test_evaluation_failure(self, mock):

        mock.side_effect = [
            mock_response("Resposta preservada.", FAST_MODEL),
            RuntimeError("Falha na avaliação"),
        ]

        result = run_roma("Pergunta", "fast")

        self.assertEqual(
            result["answer"],
            "Resposta preservada.",
        )
        self.assertEqual(
            result["evaluation"],
            "INDISPONÍVEL",
        )

    @patch("roma.nodes.execute_chain")
    def test_revision_failure(self, mock):

        mock.side_effect = [
            mock_response("Resposta original.", FAST_MODEL),
            mock_response("REVISAR", FAST_MODEL),
            RuntimeError("Falha na revisão"),
            mock_response("REVISAR", FAST_MODEL),
        ]

        result = run_roma("Pergunta", "fast")

        self.assertEqual(result["revisions"], 1)
        self.assertEqual(
            result["answer"],
            "Resposta original.",
        )
        self.assertTrue(result["warnings"])

    def test_empty_question(self):

        with self.assertRaises(ValueError):
            run_roma("")

    def test_invalid_strategy(self):

        with self.assertRaises(ValueError):
            run_roma("Pergunta", "invalid")


if __name__ == "__main__":
    unittest.main()
