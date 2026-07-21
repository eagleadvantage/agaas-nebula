#!/usr/bin/env python3
"""
Semantic Similarity Rating (SSR) Pipeline

Convert LLM textual responses to Likert-scale probability distributions using
embedding cosine similarity to anchor statements.

Paper: arXiv:2510.08338
"LLMs Reproduce Human Purchase Intent via Semantic Similarity Elicitation of Likert Ratings"
"""

import json
import sys
import argparse
from typing import Any, Dict, List, Literal
import numpy as np
from pathlib import Path

try:
    import anthropic
except ImportError:
    anthropic = None

try:
    from openai import OpenAI as OpenAIClient
except ImportError:
    OpenAIClient = None

try:
    import numpy as np
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    print("Error: numpy and scikit-learn required. Install: pip install numpy scikit-learn")
    sys.exit(1)


class SSRPipeline:
    """Semantic Similarity Rating pipeline."""

    def __init__(
        self,
        llm_model: str = "claude-sonnet-4-6",
        embedding_model: str = "openai",
        embedding_api: Literal["openai"] = "openai",
    ):
        """
        Initialize SSR pipeline.

        Args:
            llm_model: Model for textual elicitation (claude-sonnet, gpt-4, etc.)
            embedding_model: Embedding model name
            embedding_api: API provider for embeddings
        """
        self.llm_model = llm_model
        self.embedding_model = embedding_model
        self.embedding_api = embedding_api

        # Initialize clients
        if "claude" in llm_model.lower():
            if anthropic is None:
                raise ImportError("anthropic library required. Install: pip install anthropic")
            self.llm_client = anthropic.Anthropic()
        elif "gpt" in llm_model.lower():
            if OpenAIClient is None:
                raise ImportError("openai library required. Install: pip install openai")
            self.llm_client = OpenAIClient()
        else:
            raise ValueError(f"Unsupported LLM: {llm_model}")

        if embedding_api == "openai":
            if OpenAIClient is None:
                raise ImportError("openai library required")
            self.embedding_client = OpenAIClient()
        else:
            raise ValueError(f"Unsupported embedding API: {embedding_api}")

        # Default anchors (Likert 1-5 for purchase intent)
        self.default_anchors = {
            1: "I would definitely not purchase this product",
            2: "I would probably not purchase this product",
            3: "I might or might not purchase this product",
            4: "I would probably purchase this product",
            5: "I would definitely purchase this product",
        }

        # Cache embeddings to avoid duplicate API calls
        self.embedding_cache: Dict[str, np.ndarray] = {}

    def elicit_response(self, concept: str, persona: Dict[str, Any]) -> str:
        """
        Step 1: Textual elicitation. Prompt LLM to reason about a concept.

        Args:
            concept: Product/design concept description
            persona: {age, gender, income, location, context, ...}

        Returns:
            LLM's free-text response explaining reasoning
        """
        # Build demographic context
        age = persona.get("age", "30")
        gender = persona.get("gender", "unspecified")
        income = persona.get("income", "moderate")
        location = persona.get("location", "United States")
        context = persona.get("context", "")

        prompt = f"""You are a {age}-year-old {gender}.
Household income: {income}.
Location: {location}.
{f'Additional context: {context}' if context else ''}

Product/Concept to evaluate:
{concept}

Would you purchase or recommend this? Explain your reasoning in 2-3 sentences. Be honest about tradeoffs (price, quality, fit for your needs, etc.)."""

        if "claude" in self.llm_model.lower():
            response = self.llm_client.messages.create(
                model=self.llm_model,
                max_tokens=200,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text
        elif "gpt" in self.llm_model.lower():
            response = self.llm_client.chat.completions.create(
                model=self.llm_model,
                max_tokens=200,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.choices[0].message.content
        else:
            raise ValueError(f"Unsupported LLM: {self.llm_model}")

    def get_embedding(self, text: str) -> np.ndarray:
        """
        Step 2: Get embedding for text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector (numpy array)
        """
        # Check cache first
        if text in self.embedding_cache:
            return self.embedding_cache[text]

        if self.embedding_api == "openai":
            response = self.embedding_client.embeddings.create(
                model="text-embedding-3-small", input=text
            )
            embedding = np.array(response.data[0].embedding)
        else:
            raise ValueError(f"Unsupported embedding API: {self.embedding_api}")

        # Cache result
        self.embedding_cache[text] = embedding
        return embedding

    def map_to_likert(
        self, response_text: str, anchors: Dict[int, str] = None
    ) -> Dict[str, Any]:
        """
        Step 3: Map response to Likert distribution via cosine similarity.

        Args:
            response_text: LLM's response text
            anchors: {1: "...", 2: "...", ...} or None for default

        Returns:
            {
                'distribution': [p1, p2, p3, p4, p5],
                'mean': float,
                'mode': int,
                'confidence': float (max probability)
            }
        """
        if anchors is None:
            anchors = self.default_anchors

        # Get embeddings
        response_vec = self.get_embedding(response_text)

        anchor_vecs = {i: self.get_embedding(text) for i, text in anchors.items()}

        # Compute cosine similarities
        similarities = []
        for i in sorted(anchors.keys()):
            sim = cosine_similarity(
                response_vec.reshape(1, -1), anchor_vecs[i].reshape(1, -1)
            )[0, 0]
            similarities.append(sim)

        similarities = np.array(similarities)

        # Normalize to probability distribution (softmax)
        distribution = np.exp(similarities) / np.sum(np.exp(similarities))

        # Compute statistics
        likert_points = np.array(sorted(anchors.keys()))
        mean = float(np.sum(distribution * likert_points))
        mode = int(likert_points[np.argmax(distribution)])
        confidence = float(np.max(distribution))

        return {
            "distribution": distribution.tolist(),
            "mean": mean,
            "mode": mode,
            "confidence": confidence,
        }

    def process_concept_persona_pair(
        self, concept: Dict[str, Any], persona: Dict[str, Any], anchors: Dict[int, str] = None
    ) -> Dict[str, Any]:
        """
        Run full SSR pipeline on one concept-persona pair.

        Returns:
            {
                'concept_id': str,
                'persona_id': str,
                'explanation': str,
                'distribution': [p1, p2, p3, p4, p5],
                'mean': float,
                'mode': int,
                'confidence': float
            }
        """
        # Step 1: Elicit response
        concept_text = concept.get("description", concept.get("name", ""))
        response_text = self.elicit_response(concept_text, persona)

        # Step 3: Map to Likert
        likert_result = self.map_to_likert(response_text, anchors)

        return {
            "concept_id": concept.get("id", "unknown"),
            "persona_id": persona.get("id", "unknown"),
            "explanation": response_text,
            "distribution": likert_result["distribution"],
            "mean": likert_result["mean"],
            "mode": likert_result["mode"],
            "confidence": likert_result["confidence"],
        }

    def process_batch(
        self,
        concepts: List[Dict[str, Any]],
        personas: List[Dict[str, Any]],
        anchors: Dict[int, str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Process all concept-persona pairs.

        Args:
            concepts: [{id, name, description}, ...]
            personas: [{id, age, gender, income, location, ...}, ...]
            anchors: Optional custom anchors

        Returns:
            List of results (one per concept-persona pair)
        """
        results = []

        for persona in personas:
            for concept in concepts:
                result = self.process_concept_persona_pair(concept, persona, anchors)
                results.append(result)
                print(
                    f"Processed: {concept.get('id')} x {persona.get('id')} | Mean: {result['mean']:.2f}"
                )

        return results


def main():
    parser = argparse.ArgumentParser(
        description="Semantic Similarity Rating (SSR) Pipeline"
    )
    parser.add_argument("--concepts", required=True, help="Path to concepts.json")
    parser.add_argument("--personas", required=True, help="Path to personas.json")
    parser.add_argument("--output", default="ssr_results.jsonl", help="Output file (JSONL)")
    parser.add_argument("--llm-model", default="claude-sonnet-4-6", help="LLM model")
    parser.add_argument("--embedding-model", default="openai", help="Embedding model")
    parser.add_argument(
        "--anchors",
        help="Optional custom anchors.json file (format: {1: '...', 2: '...', ...})",
    )

    args = parser.parse_args()

    # Load inputs
    with open(args.concepts) as f:
        concepts = json.load(f)

    with open(args.personas) as f:
        personas = json.load(f)

    anchors = None
    if args.anchors:
        with open(args.anchors) as f:
            anchors = json.load(f)

    # Run pipeline
    print(f"SSR Pipeline: {len(concepts)} concepts x {len(personas)} personas")
    print(f"LLM: {args.llm_model}, Embeddings: {args.embedding_model}")

    pipeline = SSRPipeline(
        llm_model=args.llm_model,
        embedding_model=args.embedding_model,
        embedding_api="openai",
    )

    results = pipeline.process_batch(concepts, personas, anchors)

    # Write results (JSONL format)
    with open(args.output, "w") as f:
        for result in results:
            f.write(json.dumps(result) + "\n")

    print(f"\nResults written to: {args.output}")
    print(f"Total: {len(results)} results")

    # Summary stats
    means = [r["mean"] for r in results]
    print(
        f"Mean ratings: min={min(means):.2f}, max={max(means):.2f}, avg={np.mean(means):.2f}"
    )


if __name__ == "__main__":
    main()
