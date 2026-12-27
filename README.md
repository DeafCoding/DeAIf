# deAIf

An AI assistant you talk to in sign language. You sign, deAIf understands, answers, and signs back.

Built for the Sign-Speak IRIS 5 Hackathon by a Deaf colombian developer.

**Live demo:** https://deaif.onrender.com

## What it does

- **Live chat (hands-free):** Sign to your camera. deAIf detects when you stop, recognizes your ASL, answers with an AI, and an avatar signs the answer back. No buttons.
- **Interpreter (two-way):** A hearing person speaks and deAIf signs it to you. You sign and deAIf speaks it aloud for them. A free interpreter when you don't have one.
- **Current info:** deAIf can pull live information from the web.
- **Upload:** Record or upload a clip if you prefer.

## How Sign-Speak is used

- **IRIS 5 recognition** turns ASL video into text, over REST and real-time WebRTC.
- **Sign Activity Detection** triggers recognition hands-free.
- **SLG avatar (slg.3)** turns text into a signing video, so deAIf answers in sign.

## Tech

- Flask (Python) backend
- Sign-Speak API: recognition, avatar generation, real-time sessions
- Groq (gpt-oss) language model
- Tavily web search
- WebRTC for live sign recognition

## Run locally

\`\`\`
pip install -r requirements.txt
export SIGN_SPEAK_API_KEY="..."
export GROQ_API_KEY="..."
export TAVILY_API_KEY="..."
flask --app app run
\`\`\`

## Author

Juan Gomez (DeafCoding), Deaf developer, MS Cybersecurity student.
