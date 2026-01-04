FROM ros:noetic-ros-base

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Europe/Paris

RUN apt-get update && apt-get install -y \
    git nano python3-pip python3-dev python3-setuptools python3-smbus \
    i2c-tools curl wget net-tools iputils-ping v4l-utils \
    build-essential cmake libjpeg-dev \
    ros-noetic-rosbridge-server ros-noetic-joy && \
    rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/jacksonliam/mjpg-streamer.git /opt/mjpg-streamer && \
    cd /opt/mjpg-streamer/mjpg-streamer-experimental && \
    make && make install

# RUN pip3 install adafruit-circuitpython-pca9685
RUN pip3 install Adafruit_PCA9685


ENV EXOMY_WS=/root/exomy_ws
RUN mkdir -p $EXOMY_WS/src/exomy

COPY launch        $EXOMY_WS/src/exomy/launch
COPY src           $EXOMY_WS/src/exomy/src
COPY scripts       $EXOMY_WS/src/exomy/scripts
COPY msg           $EXOMY_WS/src/exomy/msg
COPY config        $EXOMY_WS/src/exomy/config
COPY gui           $EXOMY_WS/src/exomy/gui
COPY resources     $EXOMY_WS/src/exomy/resources
COPY CMakeLists.txt $EXOMY_WS/src/exomy/CMakeLists.txt
COPY package.xml    $EXOMY_WS/src/exomy/package.xml

RUN echo "source /opt/ros/noetic/setup.bash" >> /root/.bashrc

COPY entrypoint.sh /exomy_entrypoint.sh
RUN chmod +x /exomy_entrypoint.sh
ENTRYPOINT ["/exomy_entrypoint.sh"]
