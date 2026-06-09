# PfChat

PfChat is a local AI chat application and currently serves as the presentation layer for a larger system that is 
still taking shape.

At this point the project has most of the infrastructure I originally set out to build. Configuration is stable, 
conversation persistence exists, the frontend is talking to the backend cleanly, and there is already a hook into the 
speech synthesis system. There are still missing pieces, but they are increasingly feature problems rather than 
foundation problems. Development should begin moving faster from here as I spend less time rebuilding core systems and 
more time extending them.

The next major goal is further decoupling. FastAPI currently manages conversation state and provider interactions, but 
I do not expect that to remain its final responsibility. The direction I am exploring is a central orchestration model 
with service-specific logic living in separate services while PfChat remains responsible for presentation and user 
interaction. In that world, the frontend would discover available services through a central orchestrator rather than 
knowing how those services work internally.

What excites me most about the current state of the project is that the boundaries are becoming clear. PfChat should 
remain focused on presenting information and accepting user input. With that boundary in place, and an orchestration 
layer acting as a compatibility layer between services, development of new features should be straightforward. If I 
get this right, I should be able to continue building and replacing backend systems without constantly rebuilding the 
frontend.
