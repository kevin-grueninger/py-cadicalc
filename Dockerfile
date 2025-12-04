# Run cadicalc in a container for testing
# Usage: docker build -t cadicalc .
#        docker run -it cadicalc

FROM python:3.12

# Install system dependencies for Qt
RUN apt-get update && \
    apt-get install -y \
    libdbus-1-dev \
    libegl1-mesa-dev \
    libgl1 \
    libglib2.0-0 \
    libglu1-mesa-dev \
    libx11-xcb1 \
    libxcb-cursor0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-render-util0 \
    libxcb-shape0 \
    libxcb-shm0 \
    libxcb-sync1 \
    libxcb-xfixes0 \
    libxcb-xinerama0 \
    libxcb-xkb1 \
    libxcb1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxkbcommon-x11-0 \
    libxkbcommon0 \
    libxrender1 \
    qt6-base-dev \
    qt6-base-dev-tools \
    && \
    rm -rf /var/lib/apt/lists/*

# Copy the current folder to /opt/cadicalc in the container
COPY . /opt/cadicalc
RUN rm -rf /opt/cadicalc/.venv && \
    rm  /opt/cadicalc/poetry.lock

# Install cadicalc dependencies
WORKDIR /opt/cadicalc

# Create an empty setup.cfg to silence a warning from poetry
# then install dependencies including dev dependencies
RUN touch 'setup.cfg' && \
    pip install --upgrade pip && \
    pip install poetry && \
    poetry config virtualenvs.create false && \
    poetry install --with dev


    # Disable MIT-SHM since we are running in a container
ENV QT_X11_NO_MITSHM=1

