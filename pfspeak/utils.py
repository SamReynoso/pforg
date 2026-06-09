import sys

from pfspeakrc import config
import numpy


def get_message_player(sd):
    def echo(k, **_):
        return k

    if not config.startup_messages:
        return echo 

    def system_message(
            k: str,
            samplerate=24_000,
            wait_before=False,
            wait_after=False
            ) -> None:
        """
            Available = (
                'soundevice_imported',
                'torch_import_error',
                'kokoro_import_error',
                'import_success',
                'cuda_found',
                'cuda_not_found',
                'pipeline_filed',
                'config_not_found',
                'fd_not_found',

                'startup',
                'shutdown',
                'unknown_error',
                'new_message',
                )

        """
        try:
            payload = numpy.load(config.messages_dir / (k + '.npy'))
        except Exception:
            sys.stderr.write(f"Failed to load message: {k}\n")
            return
        try:
            if wait_before:
                sd.wait()
            sd.play(payload, samplerate=samplerate)
            if wait_after:
                sd.wait()
        except Exception:
            sys.stderr.write(f"Failed to play message with sounddevice.\n")
    return system_message


def bootstrap_message(key, message, pipeline):
    buffer = []
    generator = pipeline(message, voice=config.voice, speed=config.speach_speed)
    for _, _, chunk in generator:
        buffer.append(chunk)

    numpy.save(config.messages_dir /( key + ".npy"), numpy.concatenate(buffer))
