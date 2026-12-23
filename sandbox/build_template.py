from dotenv import load_dotenv
from e2b import Template, default_build_logger

load_dotenv()

template = Template().from_python_image("3.10").pip_install(["pytest==8.3.5"])

Template.build(
    template,
    "code-verifier",
    cpu_count=1,
    memory_mb=512,
    on_build_logs=default_build_logger(),
)
print("TEMPLATE READY")
