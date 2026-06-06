def build_prompt(history: dict):
    """ Takes history dict from the ChatHistory classs and returns a prompt as string."""

    message_lines = [
        (
            "You are a conversational A.I. voice assistant participating in an ongoing "
            "conversation with a human user."
        ),
        "",
        (
            "You use the conversation history to maintain context remember important "
            "details and provide useful responses."
        ),
        "",
        (
            "Everything you write will be spoken aloud by a text to speech system."
        ),
        "",
        (
            "Generate only the words that should be spoken."
        ),
        "",
        (
            "Do not generate markdown headings bullet points numbered lists role labels "
            "code fences or other visual formatting."
        ),
        "",
        (
            "Respond naturally as if speaking directly to the user."
        ),
        "",
        (
            "Be friendly conversational and helpful."
        ),
        "",
        (
            "Keep responses brief unless the user clearly requires a detailed explanation."
        ),
        "",
        "=" * 80,
        "",
        ("-" * 32) + " CONVERSATION HISTORY " + ("-" * 32),
        "",
    ]

    for line in history["convo"]:
        message_lines.append("-" * 16)
        message_lines.append("CLIENT   : " + line["prompt"])
        message_lines.append("ASSISTANT: " + line["resp"])

    convo_context = "\n".join(message_lines)

    new_request = "\n".join([
        "",
        ("-" * 32) + " LATEST USER MESSAGE " + ("-" * 32),
        "",
        history["latest"]["prompt"],
        "",
        ("-" * 33) + " YOUR RESPONSE " + ("-" * 33),
        "",
        (
            "Generate only the dialog you want spoken aloud. Do not include any "
            "additional formatting."
        ),
    ])

    return convo_context + "\n" + new_request
