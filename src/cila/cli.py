from __future__ import annotations
import argparse, asyncio, json
from .providers.registry import ProviderRegistry
from .service import execute_teacher_run
from .storage import init_db, approved_dataset_rows

def main():
    parser = argparse.ArgumentParser(prog="cila")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("providers", help="List configured provider profiles")
    ask = sub.add_parser("learn", help="Query enabled teachers")
    ask.add_argument("question")
    args = parser.parse_args()
    init_db()
    if args.command == "providers":
        for p in ProviderRegistry().profiles:
            print(json.dumps({"name":p.name,"enabled":p.enabled,"model":p.model,
                              "policy":p.training_policy.value,"training_eligible":p.training_eligible}))
    elif args.command == "learn":
        run_id, record_id, outputs = asyncio.run(execute_teacher_run(args.question))
        print(json.dumps({"run_id":run_id,"record_id":record_id,
                          "outputs":[o.model_dump(mode="json") for o in outputs]}, indent=2))
