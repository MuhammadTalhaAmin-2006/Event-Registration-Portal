# Event Registration Portal

The portal lets users browse events, register and manage their bookings. Administrators can create, edit and delete events.

## Phase 2 lab

Open [the portal](http://192.168.48.10/events) from the host with both Ubuntu VMs running. VM1 serves Vue and forwards API requests to FastAPI on VM2. PostgreSQL accepts TCP connections on VM2's loopback address.

- [Two-VM setup, deployment and verification](docs/PHASE2_DEPLOYMENT.md)
- [Test results and known limitations](docs/PHASE2_TESTING.md)
- [Local development and architecture](docs/PHASE2_LEARNING.md)

The [Nginx site](deploy/nginx.conf) and [systemd unit](deploy/event-portal.service) match the private HTTP lab. Adjust the network, Linux user and checkout path before using them elsewhere.
