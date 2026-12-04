from dotenv import load_dotenv
from litellm import completion

load_dotenv()

def call_llm(
    prompt: str,
    model: str = "gemini/gemini-3.8-flash",
    system_prompt: str = "",
    json_mode: bool = False,
) -> str:
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    kwargs = {
        "model":model,
        "messages":messages,
        "num_retries":3,
        "fallbacks":["gemini/gemini-3.5-flash-lite"],
    }
    
    if json_mode:
        kwargs["response_format"]  = {"type": "json_object"}
    response = completion(**kwargs)
    return response.choices[0].message.content


if __name__ == "__main__":
    reply = call_llm("Say 'Gateway online!' and name one great suburb in Brisbane for dinner.")
    print(reply)