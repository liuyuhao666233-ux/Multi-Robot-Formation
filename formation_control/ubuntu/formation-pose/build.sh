g++ -std=c++17 -fPIC -shared pose.cc -o libRecorder.so $(pkg-config --cflags --libs ignition-gazebo6 ignition-plugin1-register)
