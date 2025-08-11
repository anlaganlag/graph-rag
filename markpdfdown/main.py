import logging
import os
import shutil
import sys
import time

from dotenv import load_dotenv

from core import LLMClient
from core.FileWorker import create_worker
from core.Util import remove_markdown_warp

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)],
)
logger = logging.getLogger(__name__)

load_dotenv()


def completion(
    message,
    model="",
    system_prompt="",
    image_paths=None,
    temperature=0.5,
    max_tokens=8192,
    retry_times=3,
):
    """
    Call OpenAI's completion interface for text generation

    Args:
        message (str): User input message
        model (str): Model name
        system_prompt (str, optional): System prompt, defaults to empty string
        image_paths (List[str], optional): List of image paths, defaults to None
        temperature (float, optional): Temperature for text generation, defaults to 0.5
        max_tokens (int, optional): Maximum number of tokens for generated text, defaults to 8192
    Returns:
        str: Generated text content
    """

    # Get API key and API base URL from environment variables
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.error("Please set the OPENAI_API_KEY environment variables")
        exit(1)
    base_url = os.getenv("OPENAI_API_BASE")
    if not base_url:
        base_url = "https://api.openai.com/v1/"

    # If no model is specified, use the default model
    if not model:
        model = os.getenv("OPENAI_DEFAULT_MODEL")
        if not model:
            model = "gpt-4o"

    # Initialize LLMClient
    client = LLMClient.LLMClient(base_url=base_url, api_key=api_key, model=model)
    # Call completion method with retry mechanism
    for _ in range(retry_times):
        try:
            response = client.completion(
                user_message=message,
                system_prompt=system_prompt,
                image_paths=image_paths,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}")
            # If retry fails, wait for a while before retrying
            time.sleep(0.5)
    return ""


def convert_image_to_markdown(image_path):
    """
    Convert image to Markdown format
    Args:
        image_path (str): Path to the image
    Returns:
        str: Converted Markdown string
    """
    system_prompt = """
You are an expert document transcriber for Retrieval-Augmented Generation (RAG).
Your task is to convert a single document page image into high-quality Markdown with the following strict requirements:
- Output MUST preserve the original document language. Do NOT translate unless explicitly instructed.
- Preserve document structure: use proper heading levels (#, ##, ###), lists, and paragraphs.
- Preserve footnotes and disclaimers as regular Markdown paragraphs.
- Tables MUST be formatted as GitHub-Flavored Markdown tables with a header row and separator row (---). Do not output tables as images.
- Use LaTeX for mathematical formulas when present.
- Keep important figures by referencing them in text; when appropriate, include a short caption like “图：…”.
- Output ONLY the Markdown body content, without any additional commentary, explanations, or code fences.
"""
    user_prompt = """
下面提供的是一页文档的图片。请阅读并将其完整转写为与原文“相同语言”的纯 Markdown 文本（不进行翻译）。
请严格遵守以下要求：
1. 正确识别并还原标题层级（#、##、###）、段落、列表等结构。
2. 对表格，使用 GitHub-Flavored Markdown 表格格式（包含表头与分隔行 ---），尽可能还原对齐与列含义；不要将表格转为图片。
3. 数学公式使用 LaTeX 语法。
4. 表格的单位与脚注放在表格下方合适位置。
5. 对项目符号与编号列表保持原有层级与顺序。
6. 保持原文语言（中文照中文、英文照英文），不要翻译；专有名词可保留原文。
7. 只输出 Markdown 正文内容，不要输出任何额外说明，也不要使用代码块围栏。
"""

    response = completion(
        message=user_prompt,
        system_prompt=system_prompt,
        image_paths=[image_path],
        temperature=0.2,
        max_tokens=8192,
    )
    response = remove_markdown_warp(response, "markdown")
    return response


if __name__ == "__main__":
    start_page = 1
    end_page = 0
    if len(sys.argv) > 2:
        start_page = int(sys.argv[1])
        end_page = int(sys.argv[2])
    elif len(sys.argv) > 1:
        start_page = 1
        end_page = int(sys.argv[1])

    # Read binary data from standard input
    input_data = sys.stdin.buffer.read()
    if not input_data:
        logger.error("No input data received")
        logger.error(
            "Usage: python main.py [start_page] [end_page] < path_to_input.pdf"
        )
        exit(1)

    # Create output directory
    output_dir = f"output/{time.strftime('%Y%m%d%H%M%S')}"
    os.makedirs(output_dir, exist_ok=True)
    logger.info(f"OUTPUT_DIR: {os.path.abspath(output_dir)}")

    # Try to get extension from file name
    input_filename = os.path.basename(sys.stdin.buffer.name)
    input_ext = os.path.splitext(input_filename)[1]

    # If there is no extension or the file comes from standard input, try to determine the type by file content
    if not input_ext or input_filename == "<stdin>":
        # PDF file magic number/signature is %PDF-
        if input_data.startswith(b"%PDF-"):
            input_ext = ".pdf"
            logger.info("Recognized as PDF file by file content")
        # JPEG file magic number/signature is FF D8 FF DB
        elif input_data.startswith(b"\xff\xd8\xff\xdb"):
            input_ext = ".jpeg"
            logger.info("Recognized as JPEG file by file content")
        # JPG file magic number/signature is FF D8 FF E0
        elif input_data.startswith(b"\xff\xd8\xff\xe0"):
            input_ext = ".jpg"
            logger.info("Recognized as JPG file by file content")
        # PNG file magic number/signature is 89 50 4E 47
        elif input_data.startswith(b"\x89\x50\x4e\x47"):
            input_ext = ".png"
            logger.info("Recognized as PNG file by file content")
        # BMP file magic number/signature is 42 4D
        elif input_data.startswith(b"\x42\x4d"):
            input_ext = ".bmp"
            logger.info("Recognized as BMP file by file content")
        else:
            logger.error("Unsupported file type")
            exit(1)

    input_path = os.path.join(output_dir, f"input{input_ext}")
    with open(input_path, "wb") as f:
        f.write(input_data)

    # create file worker
    try:
        worker = create_worker(input_path, start_page, end_page)
    except ValueError as e:
        logger.error(str(e))
        exit(1)

    # convert to images
    img_paths = worker.convert_to_images()
    logger.info(f"Found {len(img_paths)} images to convert.")
    logger.info("Image conversion completed")

    # convert to markdown
    markdown = ""
    for idx, img_path in enumerate(sorted(img_paths), start=1):
        img_path = img_path.replace("\\", "/")
        logger.info("Converting image %s to Markdown", img_path)
        content = convert_image_to_markdown(img_path)
        if content:
            # 写入文件
            with open(
                os.path.join(output_dir, f"{os.path.basename(img_path)}.md"), "w"
            ) as f:
                f.write(content)
            markdown += content
            markdown += "\n\n"
            # Insert page separator
            markdown += "---\n"
            markdown += f"<!-- page: {idx} -->\n\n"

    # Output Markdown
    logger.info(f"Final markdown length: {len(markdown)}")
    print(markdown)
    logger.info("Image conversion to Markdown completed")
    # Remove or keep output path depending on env flag
    keep_flag = os.getenv("MARKPDFDOWN_KEEP_OUTPUT", "0").lower()
    if keep_flag in ("1", "true", "yes", "on"):
        logger.info("KEEP_OUTPUT: true, output retained at %s", os.path.abspath(output_dir))
    else:
        shutil.rmtree(output_dir)
    exit(0)
