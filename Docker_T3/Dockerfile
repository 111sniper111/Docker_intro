FROM ros:humble

# Set the shell to bash
SHELL ["/bin/bash", "-c"]

# Install the demo packages directly during the build phase
RUN apt-get update && apt-get install -y \
    ros-humble-demo-nodes-cpp \
    ros-humble-demo-nodes-py \
    && rm -rf /var/lib/apt/lists/*

# Auto-source ROS 2 on every startup
RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc

CMD ["bash"]