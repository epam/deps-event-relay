from deps_event_relay.domain.model import EventClassBuilder, EventToRelay


def test_event_class_builder__fields_are_passed__valid_class_built() -> None:
    expected_fields = {
        "int_field": int,
        "float_field": float,
        "str_field": str,
        "bool_field": bool,
        "list_field": list[int],
        "dict_field": dict[str, str],
    }
    builder = EventClassBuilder.with_type("TestEventClass")
    for name, type_ in expected_fields.items():
        builder = builder.with_field(name, type_)

    ResultingClass = builder.build()
    event_instance = ResultingClass(
        int_field=1,
        float_field=1.0,
        str_field="test",
        bool_field=False,
        list_field=[1, 2, 3],
        dict_field={"some_key": "some_value"},
    )
    assert isinstance(event_instance, EventToRelay)
    assert event_instance.int_field == 1
    assert event_instance.float_field == 1.0
    assert event_instance.str_field == "test"
    assert event_instance.bool_field == False
    assert event_instance.list_field == [1, 2, 3]
    assert event_instance.dict_field == {"some_key": "some_value"}

    assert event_instance.as_camelcase_dict() == {
        "intField": 1,
        "floatField": 1.0,
        "strField": "test",
        "boolField": False,
        "listField": [1, 2, 3],
        "dictField": {"someKey": "some_value"},
    }


def test_event_class_builder__no_fields_are_passed__valid_class_built() -> None:
    cls = EventClassBuilder.with_type("TestEventClass").build()
    assert (instance := cls())
    assert instance.as_camelcase_dict() == {}
