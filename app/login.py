import getpass
import sys

from huggingface_hub import login, whoami

token = getpass.getpass("Paste your Hugging Face token and press Enter. Nothing will show: ").strip()
try:
    login(token=token, add_to_git_credential=False)
    print("Saved. Signed in as", whoami()["name"])
except Exception:
    print("That token did not work. Run: tts login")
    sys.exit(1)
