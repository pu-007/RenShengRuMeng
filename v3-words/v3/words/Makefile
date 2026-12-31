CXXFLAGS = -std=c++20 -O3 -Wall -Wextra $(shell pkg-config --cflags cairo-ft)
LDLIBS = $(shell pkg-config --libs cairo-ft)

out/press: press.cpp $(wildcard *.hpp)
	mkdir -p out
	$(CXX) $(CXXFLAGS) press.cpp $(LDLIBS) -o $@

out/cut: cut.cpp
	mkdir -p out
	$(CXX) $(CXXFLAGS) cut.cpp $(LDLIBS) -o $@
