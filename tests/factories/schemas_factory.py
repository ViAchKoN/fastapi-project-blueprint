import factory

from core import schemas


class ItemBaseSchemaFactory(factory.Factory):
    class Meta:
        model = schemas.ItemBaseSchema

    name = factory.Faker("word")
    number = factory.Faker("pyint")
    is_valid = factory.Faker("boolean")


class ItemDetailedBaseSchemaFactory(factory.Factory):
    class Meta:
        model = schemas.ItemDetailedBaseSchema

    name = factory.Faker("word")
    number = factory.Faker("pyint")
    is_valid = factory.Faker("boolean")
    description = factory.Faker("sentence")
    tags = factory.List([factory.Faker("word"), factory.Faker("word")])
    external_id = factory.Faker("uuid4")


class ItemDetailedSchemaFactory(factory.Factory):
    class Meta:
        model = schemas.ItemDetailedSchema

    id = factory.Sequence(lambda n: n + 1)
    name = factory.Faker("word")
    number = factory.Faker("pyint")
    is_valid = factory.Faker("boolean")
    description = factory.Faker("sentence")
    tags = factory.List([factory.Faker("word"), factory.Faker("word")])
    external_id = factory.Faker("uuid4")
