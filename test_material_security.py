from database.materials import get_material


print("==============================")
print("MATERIAL SECURITY TEST")
print("==============================")


MATERIAL_ID = 64

REAL_USER_ID = 6
FAKE_USER_ID = 1


print("\nTesting with real owner...")

material = get_material(
    material_id=MATERIAL_ID,
    user_id=REAL_USER_ID,
)

print(
    "Real user result:",
    "ACCESS GRANTED" if material else "ACCESS DENIED",
)


print("\nTesting with another user...")

material = get_material(
    material_id=MATERIAL_ID,
    user_id=FAKE_USER_ID,
)

print(
    "Other user result:",
    "ACCESS GRANTED ❌" if material else "ACCESS DENIED ✅",
)