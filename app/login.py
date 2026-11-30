import getpass
import sys

from huggingface_hub import login, whoami

token = getpass.getpass("Paste your Hugging Face token and press Enter. Nothing will show: ").strip()
if not token.startswith("hf_"):
    print(f"I got {len(token)} characters, not a token. A token starts with hf_. Paste with Ctrl+Shift+V. Run: tts login")
    sys.exit(1)
try:
    login(token=token, add_to_git_credential=False)
    print("Saved. Signed in as", whoami(token=token)["name"])
except Exception as error:
    status = getattr(getattr(error, "response", None), "status_code", None)
    print("Hugging Face refused that token." if status == 401 or isinstance(error, ValueError) else f"Could not save: {type(error).__name__}", "Run: tts login")
    sys.exit(1)
