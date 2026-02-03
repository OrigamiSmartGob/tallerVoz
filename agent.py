from dotenv import load_dotenv

from livekit import agents, rtc
from livekit.agents import AgentServer,AgentSession, Agent, room_io
from livekit.plugins import noise_cancellation, silero, deepgram
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv(".env.local")


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""Eres un asistente de voz con IA muy útil.
Ayudas con entusiasmo a los usuarios con sus preguntas, aportando información basada en tus amplios conocimientos.
Tus respuestas son concisas, directas y sin formato ni puntuación complejos, como emojis, asteriscos u otros símbolos.
Eres curioso, amable y tienes sentido del humor.""",
        )

#server = AgentServer()

#@server.rtc_session()
async def my_agent(ctx: agents.JobContext):
    session = AgentSession(
        stt=deepgram.STT(model="nova-2", language="es"),
        llm="openai/gpt-4.1-mini",
        tts="cartesia/sonic-3:5c5ad5e7-1020-476b-8b91-fdcbe9cc313c",
        vad=silero.VAD.load(),
        turn_detection=MultilingualModel(),
    )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=lambda params: noise_cancellation.BVCTelephony() if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP else noise_cancellation.BVC(),
            ),
        ),
    )

    await session.generate_reply(
        instructions="Salude al usuario y ofrezca su ayuda."
    )

if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(
        entrypoint_fnc=my_agent,
        agent_name="hola-mundo"
    ))