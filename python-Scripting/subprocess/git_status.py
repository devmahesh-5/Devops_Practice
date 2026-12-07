import subprocess
result = subprocess.run(["git","status"])

print(result)
print(f"return code : {result.returncode}")

assert result.returncode == 0