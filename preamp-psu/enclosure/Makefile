OPENSCAD ?= "/c/Program Files/OpenSCAD/openscad.exe"
SCAD     := preamp-psu-case.scad
STL_DIR  := stl
RENDER_DIR := renders

.PHONY: all stl renders clean preview

all: stl renders

stl: $(STL_DIR)/base.stl $(STL_DIR)/lid.stl $(STL_DIR)/powerpole_clip.stl

$(STL_DIR)/base.stl: $(SCAD) | $(STL_DIR)
	$(OPENSCAD) -o $@ -D 'part="base"' $(SCAD)

$(STL_DIR)/lid.stl: $(SCAD) | $(STL_DIR)
	$(OPENSCAD) -o $@ -D 'part="lid"' $(SCAD)

$(STL_DIR)/powerpole_clip.stl: $(SCAD) | $(STL_DIR)
	$(OPENSCAD) -o $@ -D 'part="powerpole_clip"' $(SCAD)

$(STL_DIR)/preview.stl: $(SCAD) | $(STL_DIR)
	$(OPENSCAD) -o $@ -D 'part="assembly"' $(SCAD)

preview: $(STL_DIR)/preview.stl

renders: $(RENDER_DIR)/base.png $(RENDER_DIR)/lid.png $(RENDER_DIR)/assembly.png

$(RENDER_DIR)/base.png: $(SCAD) | $(RENDER_DIR)
	$(OPENSCAD) -o $@ --imgsize=1600,1000 --viewall --autocenter --colorscheme=Tomorrow -D 'part="base"' $(SCAD)

$(RENDER_DIR)/lid.png: $(SCAD) | $(RENDER_DIR)
	$(OPENSCAD) -o $@ --imgsize=1600,1000 --viewall --autocenter --colorscheme=Tomorrow -D 'part="lid"' $(SCAD)

$(RENDER_DIR)/assembly.png: $(SCAD) | $(RENDER_DIR)
	$(OPENSCAD) -o $@ --imgsize=1600,1000 --viewall --autocenter --colorscheme=Tomorrow -D 'part="assembly"' $(SCAD)

$(STL_DIR) $(RENDER_DIR):
	mkdir -p $@

clean:
	rm -f $(STL_DIR)/*.stl $(RENDER_DIR)/*.png
