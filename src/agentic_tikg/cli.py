from __future__ import annotations

import argparse
import json

from agentic_tikg.config import get_settings
from agentic_tikg.graphdb import GraphWriter, Neo4jClient
from agentic_tikg.ingestion import DocumentLoader
from agentic_tikg.tools import configure_graph_lookup_backend
from agentic_tikg.workflow import TikgWorkflow, format_state_as_dict


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Agentic TIKG CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run extraction workflow")
    run_parser.add_argument("--text", type=str, default="", help="Input threat report text")
    run_parser.add_argument("--text-file", type=str, default="", help="Read threat report text from file")
    run_parser.add_argument(
        "--prefer-local",
        action="store_true",
        help="Use local iterative executor instead of LangGraph",
    )
    run_parser.add_argument(
        "--write-neo4j",
        action="store_true",
        help="Write extraction subgraph into Neo4j",
    )

    return parser


def _read_text(args: argparse.Namespace) -> str:
    if args.text:
        return args.text
    if args.text_file:
        return DocumentLoader().load_text_from_file(args.text_file)
    raise ValueError("Provide either --text or --text-file")


def run(args: argparse.Namespace) -> dict:
    settings = get_settings()
    text = _read_text(args)

    workflow = TikgWorkflow(max_iterations=settings.max_iterations)
    state = workflow.run(text=text, prefer_langgraph=not args.prefer_local)
    output = format_state_as_dict(state)

    if args.write_neo4j and output.get("extracted_graph"):
        client = Neo4jClient(
            uri=settings.neo4j_uri,
            user=settings.neo4j_user,
            password=settings.neo4j_password,
            database=settings.neo4j_database,
        )
        try:
            configure_graph_lookup_backend(client)
            writer = GraphWriter(client)
            writer.create_base_constraints()
            writer.merge_subgraph(state["extracted_graph"])
        finally:
            client.close()

    return output


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == "run":
        result = run(args)
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
