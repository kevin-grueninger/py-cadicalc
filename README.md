# Cadicalc

Cadicalc is a simple GUI app to help doctors generate graphics and action plans to communicate with patients about their cardiovascular risk and health. It is built using Python and Pyside6 as a Qt app.

To run this app you require Python 3.12. You can install the required dependencies using the following command.

```bash
pip install -e .
```

## Running the app

To run the app you can use the following command.

```bash
python -m cadicalc
```

This will start the app and open the main window.


## Testing

The tests are written using the `pytest` framework with `pycoverage` for coverage. To run the tests you can use the following command.

```bash
pytest --config=pyproject.toml
```
This will run the tests and generate a coverage report in the `.coverage-dir` directory. You can see the HTML coverage report by opening the `index.html` file in the `.coverage-dir/dir` directory.


## Docker

The provided Dockerfile sets up `Cadicalc` in a docker container.

You can also run the test in a docker Container for this you need to have docker installed in your machine and build the docker image using the following command:

```bash
docker build -t cadicalc:0.1
```

Then you can run the test using the following command.

Then you can build and run the test using the following command.

```bash
docker-compose up --build
```
