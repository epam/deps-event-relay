from deps_event_relay.domain.model import ReferenceLayoutStateUpdated


def test_reference_layout_state_updated__serialization__ok():
    event = ReferenceLayoutStateUpdated(
        reference_layout_id="layout-123",
        prototype_id="proto-456",
        state="Parsing",
    )

    serialized = event.as_camelcase_dict()

    assert serialized["referenceLayoutId"] == "layout-123"
    assert serialized["prototypeId"] == "proto-456"
    assert serialized["state"] == "Parsing"
