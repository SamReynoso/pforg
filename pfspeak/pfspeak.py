import sys
import time
from pfspeakrc import config

SILENT = "--silent" in sys.argv
if SILENT:
    config.startup_messages = False

from utils import get_message_player
from imports import pipeline, fd, sd

system_message = get_message_player(sd)


with open(fd, 'r') as fifo:

    backlog = []
    queue = []
    size = 0
          
    buffer = []

    stream = None

    try:
        system_message('system_ready', samplerate=config.samplerate) 

        RUN_FOREVER = True

        while RUN_FOREVER:

            time.sleep(config.latency)

            should_play = True
            should_work = True
            if stream:
                if not stream.active:
                    stream.close()
                    stream = None
                if queue != []:
                    should_work = False
            else:
                 time.sleep(3)


            # Play next audio in buffer if not already playing
            if buffer and not stream:
                chunk = buffer.pop(0)
                sd.play(chunk, samplerate=config.samplerate)
                stream = sd.get_stream() 

            
            # Read lines, add them to the backlog. Also handles magic words
            for n, line in enumerate(fifo):
                line = line.strip()
                if line in ["$EXIT", "$BREAK"]:
                    if stream and stream.active:
                        stream.stop()
                        system_message('shutdown_requested', samplerate=config.samplerate, wait_after=True)
                    backlog = []
                    buffer = []
                    queue = []
                    size = 0
                if line == "$EXIT":
                    RUN_FOREVER = False
                    break
                elif line == "$BREAK":
                    continue
                backlog.append(line)


            # Move back logged lines to the queue
            if backlog and queue == []:
                while backlog:
                    if size == 0 or size + len(backlog[0]) < config.queue_size:
                        line = backlog.pop(0)
                        size += len(line)
                        queue.append(line)
                    else:
                        break


            # Generate audio from text the queue 
            if queue and should_work:
                text = '\n'.join(queue)
                queue = []
                size = 0
                ps = time.time()
                generator = pipeline(text, voice=config.voice, speed=config.speach_speed)
                for _, _, chunk in generator:
                    buffer.append(chunk)


    except KeyboardInterrupt:
        sys.stderr.write("\nshutdown requested\n")
        system_message('shutdown_requested', samplerate=config.samplerate, wait_after=True)
    except Exception as exc:
        system_message('unexpected_error', samplerate=config.samplerate, wait_after=True)
        raise exc
