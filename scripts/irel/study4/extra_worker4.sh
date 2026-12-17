#!/bin/bash
# Study 4: a second worker on GPU 1's MIG device 0 (port 1284), beside pipeline4.sh's three workers. It uses
# pipeline4.sh's own definitions (queue, lock, memory check, worker loop), so a job runs exactly as it would there.
# Started and restarted by supervisor4.sh; exits when the queue has no waiting job.
D=$(sed -n '/^export PYTHONDONTWRITEBYTECODE/,/^run_queue() {/p' /scratch/inesh/pig_s4/code/jobs/pipeline4.sh | sed '$d')
eval "$D"
worker $DEV0 1284
