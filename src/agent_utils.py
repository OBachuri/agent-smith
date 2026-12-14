import json
from typing import Any
import ast
import re
import xml.etree.ElementTree as ET
from src.config_model import StepMetrics


def is_empty_or_empty_json(raw: Any) -> bool:
    """  Check if a string is empty
        or contains only an empty JSON object ({} or [])
    """

    if not raw:
        return False
    if not isinstance(raw, str):
        return False
    if not raw.strip():
        return True
    try:
        val_ = json.loads(raw)
        if val_:
            return False
        else:
            return True
    except json.JSONDecodeError:
        return False


def read_tools_properties(str_json: str) -> dict[str, Any]:
    """
    Read tools properties json in dict:
    {tool_name: [{property:[types]}]
    """

    if not str_json:
        return {}

    try:
        d_ = json.loads(str_json)
    except Exception as ex:
        print("Error decoding tools properties:", ex)
        return {}

    tools_atr = {}
    try:
        for i_ in d_:
            name = i_.get("name", "")
            if not name:
                continue
            pr_out = {}
            in_sh_ = i_.get("input_schema", None)
            if in_sh_:
                pr_ = in_sh_.get("properties", None)
                for p_ in pr_:
                    tt_ = pr_[p_].get("type", None)
                    if tt_:
                        pr_out[p_] = [tt_]
                        continue
                    tt_ = pr_[p_].get("anyOf", None)
                    if tt_:
                        t_ = []
                        for ap in tt_:
                            type_ = ap.get("type", None)
                            if type_:
                                t_.append(type_)
                        pr_out[p_] = t_
            tools_atr[name] = pr_out
    except Exception as ex:
        print("Error decoding tools properties:", ex)
    return tools_atr


def check_str_is_json_dict(raw: Any) -> bool:
    if not isinstance(raw, str):
        return False

    text = raw.strip()
    # Standard JSON parsing.
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        return False
    return isinstance(result, dict)


def normalize_json_arguments(raw: Any) -> dict[str, Any]:
    """Convert model tool arguments into a Python dictionary."""

    # Some providers return a dictionary instead of a JSON string.
    if isinstance(raw, dict):
        return raw

    if not isinstance(raw, str):
        raise ValueError(
            "Arguments must be a string(json), "
            f"got {type(raw).__name__}"
        )

    text = raw.strip()

    # Remove Markdown code fences at the beginning and the end
    text = re.sub(
        r"^```(?:json|python)?\s*|\s*```$",
        "",
        text,
        flags=re.IGNORECASE,
    ).strip()

    if not text:
        # raise ValueError("Empty tool arguments")
        return {}

    result: dict[str, Any] = {}
    error: str = ""

    # Standard JSON parsing.
    try:
        result = json.loads(text)
    except json.JSONDecodeError as ex:
        error += f'{ex}\n'

    if not result:
        # try to find {}
        start = text.find("{")
        if start == -1:
            error += ("Error convert json to dict -"
                      'Not fond "{"\n'
                      f'json={text[:500]}')
            raise ValueError(error)

        depth, end = 0, 0
        in_str = False
        for i, ch in enumerate(text[start:], start):
            if ch == '"' and text[i-1] != '\\':
                in_str = not in_str
            elif not in_str:
                if ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
        if end == 0:
            # error += ("Error convert json to dict -"
            #           'Not fond "}"\n'
            #           f'json={text[:500]}')
            # raise ValueError(error)
            text += "}"*(depth)
            end = len(text)
        text = text[start:end]
        # print("edit_text:",text)

    # Second try as standard JSON parsing.
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        pass

    if not result:
        # Safe fallback for Python dictionary literals:
        # single quotes, True, False, None, etc.
        try:
            result = ast.literal_eval(text)
        except (ValueError, SyntaxError):
            pass

    if not isinstance(result, dict):
        raise ValueError("Tool arguments must be a JSON object")

    return result


def is_integer(s: Any) -> bool:
    try:
        int(s)
        return True
    except ValueError:
        return False


def is_float(s: Any) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False


def _mpc_param_type_check(name: str,
                          val_: Any,
                          tools_properties_dict: dict[str, Any] = {}) -> Any:
    """ Check type of param in tool definition  """
    if not tools_properties_dict:
        return val_
    tpd_ = tools_properties_dict.get(name, {})
    if not tpd_:
        return val_
    if isinstance(val_, str):
        if "string" in tpd_:
            return val_
        v_ = val_.strip().lower()
        if (not val_) and ("null" in tpd_ or 'None' in tpd_):
            return None
        if ("integer" in tpd_ and is_integer(v_)):
            return int(v_)
        if ("number" in tpd_ and is_float(v_)):
            return float(v_)
        if "boolean" in tpd_:
            if v_ == 'false' or v_ == 'f' or v_ == '0':
                return False
            if v_ == 'true' or v_ == 't' or v_ == '1':
                return True
    return val_


def mpc_tool_have_no_param(tools_dict: dict[str, Any] = {},
                           tool_name: str = "") -> bool:
    """ Return True if tool exist and have no param """

    if tool_name and tool_name in tools_dict:
        if not tools_dict.get(tool_name, {}):
            return True
    return False


def mpc_arguments_to_python(arg_json: Any,
                            tools_dict: dict[str, Any] = {},
                            tool_name: str = ""
                            ) -> str:
    """ Convert list of function argument from json in Python style """

    if not arg_json:
        return ""

    tools_properties_dict: dict[str, Any] = {}
    if tool_name and tool_name in tools_dict:
        tools_properties_dict = tools_dict.get(tool_name, {})
        if not tools_properties_dict:
            # this tool have no parameters
            return ""

    try:
        data = normalize_json_arguments(arg_json)
    except Exception as ex:
        print("Error parse arguments as json:", ex, "\n", arg_json)
        return ""

    arg_str: str = ""

    if data:
        for d_key in data.keys():
            d = data.get(d_key, None)
            d = _mpc_param_type_check(
                str(d_key), d, tools_properties_dict)
            if d is None:
                continue
                #  arg_str += d_key + "=None"
            if arg_str:
                arg_str += ", "
            if isinstance(d, str):
                arg_str += d_key + "=" + json.dumps(d)
            else:
                arg_str += d_key + "=" + str(d)

    return arg_str


def it_is_python_code(txt: str) -> bool:
    """ Check if in text Python code"""

    if not txt or txt.strip() == '':
        return False
    try:
        # ast.parse throws a SyntaxError if the string is not valid Python
        ast.parse(txt)

        # Additional safety check: empty strings or plain single words
        # (like "Python") are technically valid single-expression ASTs,
        # but they aren't "programs". We check if there's actual structure.
        return True
    except SyntaxError:
        return False


def extract_python_blocks(str_: str) -> list[str]:
    """Prefer Python-labeled fences and skip incomplete blocks."""

    # blocks = re.findall(r"```python(.*?)```", text, re.DOTALL)
    # if blocks:
    #     return blocks
    # return [block for block in re.findall(r"```(.*?)```", text, re.DOTALL)
    #         if it_is_python_code(block)]

    if not str_:
        return []
    python_text: list[str] = []
    start = 0
    while (start >= 0):
        start = str_.find("```python", start)
        if start >= 0:
            end = str_.find("```", start + 9)
            if end > start:
                python_text.append(str_[start+9:end])
                start = end + 3
            else:
                code_txt = str_[start+9:]
                if it_is_python_code(code_txt):
                    python_text.append(code_txt)
                start = -1
    if not python_text:
        start = 0
        while (start >= 0):
            start = str_.find("```", start)
            if start >= 0:
                end = str_.find("```", start + 3)
                if end < start:
                    end = len(str_)
                code_txt = str_[start+3:end]
                if it_is_python_code(code_txt):
                    python_text.append(code_txt)
                start = end + 3

    if not python_text and it_is_python_code(str_):
        python_text.append(str_)
    return python_text


def it_is_tool_call(code_txt: str, func_lst: list[str]) -> list[str]:

    """ Check if in text Python code with tool call"""

    # First try to find with text search

    pattern = r'\b(' + '|'.join(map(re.escape, func_lst)) + r')\s*\('
    lst_ = re.findall(pattern, code_txt)
    if not lst_:
        return []

    # Check if that it was in code, not in some comments
    res_: list[str] = []

    try:
        tree = ast.parse(code_txt)
    except Exception:
        # can`t parce this text as Python code
        return []

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                name = node.func.id
                if name in lst_:
                    res_.append(name)
    return res_


def repair_xml(xml: str) -> str:
    # Escape ampersands that are not already valid XML entities
    return re.sub(
        r"&(?!#\d+;|#x[0-9a-fA-F]+;|[a-zA-Z][a-zA-Z0-9._-]*;)",
        "&amp;",
        xml
    )


def extract_xml_block(
    text: str,
    root_tag: str = "tool_call"
) -> tuple[str, int]:
    """
    Extract the first balanced XML block.
    Returns (xml_block_text, end_of_block_pos).
    root_tag: str = "ernie:tool_call"
    """

    start_pattern = re.compile(
        r"<" + re.escape(root_tag) + r"(?=[\s>/])"
    )

    match = start_pattern.search(text)

    if not match:
        return "", 0

    start = match.start()
    pos = match.end()
    depth = 1

    while pos < len(text):
        tag_start = text.find("<", pos)

        if tag_start == -1:
            break

        # Comments
        if text.startswith("<!--", tag_start):
            end = text.find("-->", tag_start + 4)
            if end == -1:
                break
            pos = end + 3
            continue

        # CDATA
        if text.startswith("<![CDATA[", tag_start):
            end = text.find("]]>", tag_start + 9)
            if end == -1:
                break
            pos = end + 3
            continue

        # Processing instructions
        if text.startswith("<?", tag_start):
            end = text.find("?>", tag_start + 2)
            if end == -1:
                break
            pos = end + 2
            continue

        # Find the end of the tag, ignoring quoted >
        quote = None
        tag_end = tag_start + 1

        while tag_end < len(text):
            char = text[tag_end]

            if quote:
                if char == quote:
                    quote = None
            elif char in ('"', "'"):
                quote = char
            elif char == ">":
                break

            tag_end += 1

        if tag_end >= len(text):
            break

        tag = text[tag_start:tag_end + 1].strip()

        closing = tag.startswith("</")
        self_closing = tag.endswith("/>")

        if closing:
            depth -= 1
        elif not tag.startswith("<!") and not self_closing:
            depth += 1

        if depth == 0:
            end = tag_end + 1
            return text[start:end], end

        pos = tag_end + 1

    return "", 0


def parse_function_tool_calls(response: str) -> list[dict]:
    """
    Parse liquid/lfm-3-1.7b tool call. Example:

    <tool_call>
        <function=read_file>
            <parameter=path>/usr/local/lib/python3.6/site-packages/sympy/physics/vector/vector.py</parameter>
        </function>
    </tool_call>
    """

    calls = []

    function_pattern = re.compile(
        r"<function=([a-zA-Z_][\w.-]*)\s*>(.*?)</function\s*>",
        re.DOTALL
    )

    parameter_pattern = re.compile(
        r"<parameter=([a-zA-Z_][\w.-]*)\s*>(.*?)</parameter\s*>",
        re.DOTALL
    )

    for function_match in function_pattern.finditer(response):
        name = function_match.group(1)
        body = function_match.group(2)

        arguments = {}

        for param_match in parameter_pattern.finditer(body):
            param_name = param_match.group(1)
            param_value = param_match.group(2).strip()

            if param_name in arguments:
                raise ValueError(f"Duplicate parameter: {param_name}")

            arguments[param_name] = param_value

        calls.append({
            "name": name,
            "arguments": arguments
        })

    return calls


def parse_ernie_tool_calls(raw_response: str) -> tuple[list[dict], str]:
    """
    Parse XML tool calls - Anthropic-style <invoke
    name="..."><parameter>...</parameter></invoke>

    return:
        res: list[dict] - list of dict, dict =
                {"name":str, arguments:{name:str, value:any}}
        Error: str - Errors text
    """

    t_str = raw_response.replace(
        "<ernie:", "<").replace(
            "</ernie:", "</")
    calls = []
    errors_ = ""
    start = t_str.find("<tool_call")
    while start >= 0:
        end = t_str.rfind("<tool_call", start)
        xml = ""
        if start == end:  # only one <tool_call
            end = t_str.rfind("</tool_call", start)
            if end >= 0:
                end = t_str.find(">", end) + 1
        else:
            xml, end = extract_xml_block(t_str[start:])
            if end > 0:
                end += start + 1
        if end > start:  # something found
            if not xml:
                xml = t_str[start:end]
            start = t_str.find("<tool_call", start + 10)
            #  print("---", xml, "---")
            root = None
            try:
                root = ET.fromstring(xml)
            except Exception as ex:
                error_ = (
                    "Error parsing tool call in Anthropic-style:"
                    f"\n{ex}\n"
                    "Source text that can't be parse as xml:\n"
                    f"```{xml}```\n")
                if xml.find("&") > 0:
                    error_ += "May be '&' must be escaped like that '&amp;'\n"
                errors_ += error_
                print(error_)

            if root is None:
                xml_e = repair_xml(xml)
                try:
                    root = ET.fromstring(xml_e)
                except Exception:
                    pass

            if root is None:
                try:
                    c_ = parse_function_tool_calls(xml)
                    if c_:
                        calls.extend(c_)
                except Exception:
                    pass
                continue

            if root.tag != "tool_call":
                continue

            for invoke in root.findall("invoke"):
                name = invoke.get("name", "")
                if not name:
                    continue

                arguments = {}

                for param in invoke.findall("parameter"):
                    key = param.get("name", "")
                    if not key:
                        continue

                    value = param.text or ""

                    # Attempt JSON decoding for non-string values
                    try:
                        value = json.loads(value)
                    except (json.JSONDecodeError, TypeError):
                        pass

                    arguments[key] = value

                calls.append({
                    "name": name,
                    "arguments": arguments
                })
        else:
            start = t_str.find("<tool_call", start + 10)

    return calls, errors_


def mpc_result_to_txt(r_str: str | list[str]) -> str | list[str]:
    # Return "result" from MCP response

    if isinstance(r_str, str) and "result" in r_str:
        try:
            # Parse as JSON into an object
            json_ = json.loads(r_str)
            return str(json_.get("result", r_str))
        except Exception:
            pass
        try:
            # Parse outer string to dict using AST
            data_dict = ast.literal_eval(r_str)
            return str(data_dict.get("result", r_str))
        except Exception:
            return r_str
    return r_str


def has_function_def(txt_code: str, function_definition: str) -> bool:
    try:
        # 1. Parse the target definition
        # (add 'pass' so it becomes valid syntax)
        target_tree = ast.parse(function_definition.strip() + "\n    pass")
        target_func = target_tree.body[0]

        # Ensure the provided definition is actually a function
        if not isinstance(target_func, ast.FunctionDef):
            return False

        # 2. Parse the code you want to check (verifies it is valid Python)
        code_tree = ast.parse(txt_code)
    except SyntaxError:
        # Returns False if txt_code or function_definition is invalid Python
        return False

    # Extract target name and parameter names
    target_name = target_func.name
    target_args = [arg.arg for arg in target_func.args.args]

    # 3. Walk through the code's AST to find a matching function definition
    for node in ast.walk(code_tree):
        if (isinstance(node, ast.FunctionDef)
           or isinstance(node, ast.AsyncFunctionDef)):
            node_args = [arg.arg for arg in node.args.args]
            if node.name == target_name and node_args == target_args:
                return True

    return False


def extract_function_code(txt_code: str, function_definition: str) -> str:
    try:
        # 1. Parse the target definition
        target_tree = ast.parse(function_definition.strip() + "\n    pass")
        target_func = target_tree.body[0]

        if not isinstance(target_func, ast.FunctionDef):
            return ""

        # 2. Parse the full code string
        code_tree = ast.parse(txt_code)
    except SyntaxError:
        return ""

    target_name = target_func.name
    target_args = [arg.arg for arg in target_func.args.args]

    # 3. Find the matching function and extract its exact source text
    for node in ast.walk(code_tree):
        if (isinstance(node, ast.FunctionDef)
           or isinstance(node, ast.AsyncFunctionDef)):
            node_args = [arg.arg for arg in node.args.args]
            if node.name == target_name and node_args == target_args:
                # Extracts the exact code block of the function from txt_code
                extracted = ast.get_source_segment(txt_code, node)
                return extracted if extracted is not None else ""

    return ""


def sb_call_check(current_call_str: str, steps: list[StepMetrics]) -> str:
    """ Check if LLM call the same previously """

    if not steps:
        return ""
    if steps[-1].sandbox_input.strip() == current_call_str.strip():
        if (len(steps) > 2
           and steps[-2].sandbox_input.strip() == current_call_str.strip()):
            return "Error: A third identical sanbox call in a row."
        return ("You try to call the same tools in a row without any change. "
                "Next the same call will fail all the task!")
    return ""
