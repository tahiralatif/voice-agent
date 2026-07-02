import argparse


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--greet", action="store_true", help="Print a greeting message")
    args = parser.parse_args()

    if args.greet:
        print("Hello! Welcome to the Sales Agent Backend.")


if __name__ == "__main__":
    main()
