# Run cadicalc in a container for testing
# Usage: docker build -t cadicalc .
#        docker run -it cadicalc

FROM ubuntu:22.04

# Install dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    cmake \
    libgmp-dev \
    libboost-program-options-dev \
    libboost-system-dev \
    libboost-thread-dev \
    libboost-filesystem-dev \
    libboost-test-dev \
    libboost-python-dev \
    python3 \
    python3-pip


# Copy the current folder to /opt/cadicalc in the container
COPY . /opt/cadicalc

# install cadicalc dependencies
WORKDIR /opt/cadicalc

RUN touch 'setup.cfg'
RUN pip install -e .[dev]
