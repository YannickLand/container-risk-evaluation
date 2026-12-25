# Compose trait oracle

From this directory, run `python generate.py` using Python 3.10 or later. This writes the fixtures and expected results as UTF-8 with LF line endings. Re-running the generator produces the same bytes; it does not need Docker or use the network.

Run `python generate.py --validate` to regenerate and check every case with `docker compose --project-name oracle --project-directory <fixture directory> [--env-file <file>] [--profile <name>] -f <file> config --format json`. The validator records the observed exit codes in `reference_status.json`, checks whether successful output includes the selected service where appropriate, and reports mismatches. It does not pull images, start containers, or derive trait expectations from Compose output.

Each case in `expected_traits.json` specifies the service, input files, options, and complete trait set. Negative and unmodelled cases still include unrelated traits, such as the image, default network and effective Linux capabilities. The package's author rulings define the capability, network and bind-source rules. `DECISIONS.md` records their interpretation and identifies superseded decisions. Keep the fixtures offline: validation checks configuration, not runtime enforcement, and the fixtures are not intended to be deployed.
