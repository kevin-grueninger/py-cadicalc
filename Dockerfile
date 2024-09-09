# Run cadicalc in a container for testing
# Usage: docker build -t cadicalc .
#        docker run -it cadicalc

FROM python:3.12-slim

# Copy the current folder to /opt/cadicalc in the container
COPY . /opt/cadicalc

# install cadicalc dependencies
WORKDIR /opt/cadicalc

RUN touch 'setup.cfg'
RUN pip install --upgrade pip
RUN pip install pytest
RUN pip install -e .[dev]
