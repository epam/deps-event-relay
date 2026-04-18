PROJECT_NAME = "event-relay"
DESCRIPTION = "Listens for the domain events and forwards them to clients, based on their permissions."
V1_PREFIX = "/v1"
BASE_API_PREFIX = "/api/event-relay"
V1_API_PREFIX = BASE_API_PREFIX + V1_PREFIX
SWAGGER_DOC_URL = "/docs"

DOCUMENTS_EXCHANGER = "Documents"
BATCH_EXCHANGER = "Batch"
FILE_EXCHANGER = "File"
REFERENCE_LAYOUT_EXCHANGER = "ReferenceLayout"

EVENTS_QUEUE = "event-relay-events"
COMMANDS_QUEUE = "event-relay-commands"

COMMANDS_CHANNEL = "EventRelayCommands"
COMMANDS_REPLIES_CHANNEL = "EventRelayCommandsReplies"

USER_DESTINATION = "User"
