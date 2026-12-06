# Dependencies and limits

Reading this guidance needs no tool or network access. Performing the workflow
needs Linux SocketCAN, a real adapter/driver on the hardware host, a visibly
identified virtual interface near the application and an explicitly qualified
Cannelloni build. Review the upstream source/licence/version and actual help
before choosing UDP/SCTP/TCP flags; optional transports depend on the build.

The mandatory private lab profile supplies exact host/adapter/interface identity,
build revision, approved endpoints, authentication/forwarding setup, privileges,
recipient/frame scope and recovery state. No generic endpoint can replace it.
Cannelloni itself supplies neither encryption nor peer authentication. SSH is
needed only when the approved route actually uses SSH forwarding. These notes
authorise no installation, privilege/network changes, frames or reconnect replay.

The skill's USB-tracing reference is a separate task-dependent diagnostic, not
an automatically installed dependency. Resolve and qualify that optional skill
only if device-scoped USB evidence is actually needed; do not broaden captures.
No live transport, reconnect/expiry or device acceptance is qualified by source
packaging tests. No dependencies are automatically downloaded.
