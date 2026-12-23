# Running


 (subsec-configure-a-runnable-class)=
## Configure a runnable class.
```python
from pconfigs import pconfig, pconfiged

@pconfiged(runnable=True)
class Main:
    config: MainConfig

    def main(self, *args, **kwargs):
        print(self.config.message)


@pconfig(constructs=Main)
class MainConfig:
    message: str


main_config = MainConfig(
    message="Hello, world!",
)
```
Now you can do,
```console
$ python -m pconfigs.run dot.path.to.main_config
Hello, world!
```

You can also give the Python file and the name of the config instance.
For example, if you saved the code above in `experiments/hello.py`, run

```console
$ python -m pconfigs.run experiments/hello.py:main_config
Hello, world!
```

Paths can be absolute or relative to the working directory. If the instance
is named `config`, you can omit `:config` on paths with a directory component,
such as `./hello.py`. Use `hello.py:config` for a bare filename because
`hello.py` still selects the attribute `py` in module `hello`. As with dotted
paths, running a config executes Python code, so only use files you trust.

Runnable configs also allow you to control the argument parser, but arguments are an anti-pattern in pconfig'd systems. Argument parsing is therefore not covered here.
