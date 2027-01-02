# Quill

Quill is an open source library that reads recipe files and checks them. Recipe apps,
shopping-list apps and printing tools embed it.

## Folders

```
quill/
  model/      the recipe model, with no outside dependencies
  checks/     checks that a recipe makes sense, such as every step using a listed ingredient
  formats/    one folder per file format, each turning bytes into the model
  testing/    sample recipes and fakes for the programs that embed Quill
docs/
examples/     small programs that embed Quill
```

## Using Quill

The program that embeds Quill reads the file, picks the format it is in, and calls that
format's `parse`. The result is a recipe, or an error that says where the file went wrong.
Then it calls `check`, which returns a list of findings and never stops a recipe from
loading.

Quantities in the model are in grams and millilitres. Programs convert them to cups or
ounces when they show them. Times in the model, such as when a recipe was
added, are in UTC. Programs show them in local time.

## Contributing

Each format lives in its own folder and depends only on `model`. Add tests with a sample
file in `testing/`.
