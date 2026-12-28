# beatapi-claude-opus-5-6

Python client for the [Claude Opus 5.6 API](https://beatapi.io/claude-opus-5-6-api) on BeatAPI. Call the Claude Messages API from Python scripts and backend services with your `BEATAPI_API_KEY`.

Check request formats in the [Claude Messages API Documentation](https://beatapi.io/docs/api-reference/text-api/claude-messages), explore prompt examples in the [Claude Opus 5.6 Prompt Gallery](https://beatapi.io/claude-opus-5-6-prompts), and view pay-as-you-go rates on [BeatAPI Pricing](https://beatapi.io/pricing).

## Installation

```bash
python -m pip install beatapi-claude-opus-5-6
export BEATAPI_API_KEY="your-api-key"
```

## Python

```python
from beatapi_opus_5_6 import send_message

reply = send_message("Explain prompt caching in two sentences.", model="claude-opus-5-6")
print(reply["content"])
```

## Pricing snapshot

Opus 5.6 costs $1.40 per million input tokens, $0.07 per million cached input tokens and $7.00 per million output tokens.

## Resources

- **Model Page**: [Claude Opus 5.6 API](https://beatapi.io/claude-opus-5-6-api)
- **Pricing**: [BeatAPI Pricing](https://beatapi.io/pricing)
- **API Reference**: [Claude Messages API Documentation](https://beatapi.io/docs/api-reference/text-api/claude-messages)
- **Prompt Examples**: [Claude Opus 5.6 Prompt Gallery](https://beatapi.io/claude-opus-5-6-prompts)
- **Repository**: [BeatAPI/claude-opus-5-6-api on GitHub](https://github.com/BeatAPI/claude-opus-5-6-api)
- **Issues**: [BeatAPI/claude-opus-5-6-api issues](https://github.com/BeatAPI/claude-opus-5-6-api/issues)
