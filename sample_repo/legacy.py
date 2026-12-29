import subprocess

password = "dummy_password"
api_key = "dummy_api_key"


def calculate(expression):
    return eval(expression)


def run_command(command):
    subprocess.run(command, shell=True)


def process_data():
    try:
        return 10 / 0
    except:
        pass