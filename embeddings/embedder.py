import ssl
import os
from sentence_transformers import SentenceTransformer

# Workaround for SSL certificate verification issues in corporate networks
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context


def load_embedder(model_name):
    hf_token = os.getenv("HF_TOKEN", None)
    return SentenceTransformer(model_name, token=hf_token)
