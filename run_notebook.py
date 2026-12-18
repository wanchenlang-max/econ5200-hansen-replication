"""Execute one course notebook in a fresh local IPython process without network sockets."""
import sys
from pathlib import Path
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

def execute(path):
    notebook = nbformat.read(path, as_version=4)
    target = Path("output/executed") / path.name
    target.parent.mkdir(parents=True, exist_ok=True)
    shell = InteractiveShell.instance()
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    count = 0
    try:
        for cell in notebook.cells:
            if cell.cell_type != "code" or not cell.source.strip():
                continue
            count += 1
            cell.execution_count = count
            with capture_output() as captured:
                result = shell.run_cell(cell.source, store_history=False)
            for label, text in [("stdout", captured.stdout), ("stderr", captured.stderr)]:
                if text:
                    cell.outputs.append(nbformat.v4.new_output("stream", name=label, text=text))
            for item in captured.outputs:
                cell.outputs.append(nbformat.v4.new_output(
                    "display_data", data=item.data, metadata=item.metadata))
            if not result.success:
                print("Error in code cell", count, "of", path.name, file=sys.stderr)
                result.raise_error()
    finally:
        nbformat.write(notebook, target)

if __name__ == "__main__":
    execute(Path(sys.argv[1]))
