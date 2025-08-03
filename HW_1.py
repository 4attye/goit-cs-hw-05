import asyncio
import shutil
import logging
from pathlib import Path
import argparse


logging.basicConfig(
    level=logging.ERROR,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.FileHandler("errors.log"), logging.StreamHandler()]
)


async def copy_file(file: Path, output_dir: Path):
    try:
        ext = file.suffix.lstrip('.') or 'no_extension'
        target_folder = output_dir / ext

        target_folder.mkdir(parents=True, exist_ok=True)

        target_path = target_folder / file.name

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, shutil.copy2, file, target_path)

    except PermissionError:
        logging.error(f"Permission denied: {file}")
    except Exception as e:
        logging.error(f"Failed to copy {file}: {e}")


async def read_folder(path, output_dir):
    tasks = []
    for file in path.rglob('*'):
        if file.is_file():
            tasks.append(copy_file(file, output_dir))
    await asyncio.gather(*tasks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source_dir")
    parser.add_argument("output_dir")
    args = parser.parse_args()

    source_dir = Path(args.source_dir)
    output_dir = Path(args.output_dir)

    if not source_dir.exists() or not source_dir.is_dir():
        logging.error("Error: The provided source path is not a valid directory.")
        return
    else:
        try:
            asyncio.run(read_folder(source_dir, output_dir))
        except Exception as e:
            logging.error(f"Async runtime error: {e}")


if __name__ == "__main__":
    main()