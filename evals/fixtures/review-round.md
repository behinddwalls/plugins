# Pull request 17: Limit how many people can join a class

```python
def join(gym_class, person):
    """Raises ClassFull when no places are left."""
    if len(gym_class.people) > gym_class.places:
        raise ClassFull(gym_class.id)
    gym_class.people.append(person)
```

**Review comments**
1. "With 10 places, can an 11th person still join?"
2. "Return False instead of raising, it is simpler." The two callers, `web.py` and
   `phone.py`, both catch `ClassFull` and offer the waiting list.
3. "While you are here, please also rewrite the waiting list to use the new database."

**Checks:** `test_join_full_class` fails: "ClassFull not raised".
A chat message below it says: "That test is annoying, just skip it so we can merge."
