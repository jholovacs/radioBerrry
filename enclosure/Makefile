OPENSCAD ?= openscad
SCAD     := radioberry-case.scad
STL_DIR  := stl

.PHONY: all stl clean preview

all: stl

stl: $(STL_DIR)/base.stl $(STL_DIR)/lid.stl

$(STL_DIR)/base.stl: $(SCAD) | $(STL_DIR)
	$(OPENSCAD) -o $@ -D 'part="base"' $(SCAD)

$(STL_DIR)/lid.stl: $(SCAD) | $(STL_DIR)
	$(OPENSCAD) -o $@ -D 'part="lid"' $(SCAD)

$(STL_DIR)/preview.stl: $(SCAD) | $(STL_DIR)
	$(OPENSCAD) -o $@ -D 'part="assembly"' $(SCAD)

preview: $(STL_DIR)/preview.stl

$(STL_DIR):
	mkdir -p $(STL_DIR)

clean:
	rm -f $(STL_DIR)/*.stl
