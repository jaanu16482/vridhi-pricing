
import argparse
from demand_model import DemandModel

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="rf")
    args = parser.parse_args()

    model = DemandModel(model_type=args.model)
    result = model.train()
    print(result)

if __name__ == "__main__":
    main()
