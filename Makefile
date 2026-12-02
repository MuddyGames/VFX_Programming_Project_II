# VFX Programming: Practical 10 / Project 02 "Ignite" render pipeline
#
#	make			the whole shabang: clean, build scene, full size frames, all four videos
#	make scene		build blend/ignite.blend from the Python script
#	make preview	render the frames at 25% size (quick look, not for submitting)
#	make frames		render the frames at full 1920x1080 (go for a walk)
#	make videos		turn the frames into MP4, MOV, AVI and MXF
#	make clean		delete the frames and videos
#
# Change a setting for one run without editing the file, e.g.
#	make preview END_FRAME=48
#
# File Parameters
BLENDER_BIN		:= blender					# name and location of blender binary // exe

# e.g. on windows blender is located in 'C://Program Files//Blender Foundation//Blender 5.3//blender'
FFMPEG_BIN		:= ffmpeg					# name and location of ffmpeg binary // exe
BLEND_FILE		:= blend/ignite.blend		# Name of Blender File (built by the script)
BLEND_SCRIPT	:= scripts/ignite_starter.py	# Python Script to run

# render directory
RENDER_DIR		:= render

# output frame image name prefix
FRAMES			:= frame_

# output frame image type
IMG_OUT			:= PNG

# first and last frame: 240 frames at 24 fps = 10 seconds
START_FRAME		:= 1
END_FRAME		:= 240

RENDER_FRMS		:= ${START_FRAME}..${END_FRAME}
# render size in percent (100 = 1920x1080, preview uses 25)
PCT				:= 100
# Render Target (relative to the .blend file, which lives in blend/, hence the ..)
RENDER_TARGET	:= //../${RENDER_DIR}/${FRAMES}

# Video Output
VIDEO_DIR		:= video
MOVIE_NAME		:= ignite
FPS				:= 24
FRAME_INPUT		:= -framerate ${FPS} -start_number ${START_FRAME} -i ${RENDER_DIR}/${FRAMES}%04d.png

# Progress Messages
MSG_START	:= "Scene Build Started: put the kettle on"
MSG_SCENE	:= "Building the scene from the Python script"
MSG_RENDER	:= "Rendering frames:this is the slow bit, go for a walk"
MSG_VIDEO	:= "Videos made: have a look in the video folder"
MSG_END		:= "Scene Build Complete:jobs oxo"
MSG_CLEAN	:= "Cleaning up Render and Video Directories"

build:
	@echo ${MSG_START}
	# Start fresh, then build, render and make the videos, in that order
	${MAKE} --no-print-directory clean scene frames videos
	@echo ${MSG_END}

scene:
	@echo ${MSG_SCENE}
	mkdir -p blend

	# Run Python script: creates the meshes, nodes and keyframes, saves the .blend
	${BLENDER_BIN} -b -P ${BLEND_SCRIPT} -- ${BLEND_FILE}

frames:
	@echo ${MSG_RENDER}
	# Create render directory (if it is not there already)
	mkdir -p ${RENDER_DIR}

	@echo ${RENDER_TARGET}

	# Renders each frame of the animation at PCT percent of full size
	${BLENDER_BIN} -b ${BLEND_FILE} --python-expr "import bpy; bpy.context.scene.render.resolution_percentage = ${PCT}" -o ${RENDER_TARGET} -F ${IMG_OUT} -f ${RENDER_FRMS}

preview:
	# Same as frames, only quarter size. Grand for gawk...not for submitting!!!.
	${MAKE} --no-print-directory frames PCT=25

videos: mp4 mov avi mxf
	@echo ${MSG_VIDEO}

mp4:
	mkdir -p ${VIDEO_DIR}
	# MP4 (H.264): plays on anything, even your phone on bus home
	${FFMPEG_BIN} -y ${FRAME_INPUT} -c:v libx264 -crf 18 -pix_fmt yuv420p ${VIDEO_DIR}/${MOVIE_NAME}.mp4

mov:
	mkdir -p ${VIDEO_DIR}
	# MOV (ProRes): Editors favourite. Big files, lovely quality
	${FFMPEG_BIN} -y ${FRAME_INPUT} -c:v prores_ks -profile:v 3 -pix_fmt yuv422p10le ${VIDEO_DIR}/${MOVIE_NAME}.mov

avi:
	mkdir -p ${VIDEO_DIR}
	# AVI (Motion JPEG): Old and reliable like my Nokia 3310
	${FFMPEG_BIN} -y ${FRAME_INPUT} -c:v mjpeg -q:v 2 -pix_fmt yuvj420p ${VIDEO_DIR}/${MOVIE_NAME}.avi

mxf:
	mkdir -p ${VIDEO_DIR}
	# MXF (DNxHR): What broadcasters use....Hefty!!! don't be pushing this one to GitHub
	${FFMPEG_BIN} -y ${FRAME_INPUT} -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v dnxhd -profile:v dnxhr_hq -pix_fmt yuv422p ${VIDEO_DIR}/${MOVIE_NAME}.mxf

.PHONY: build scene frames preview videos mp4 mov avi mxf clean

clean:
	@echo ${MSG_CLEAN}
	# Leave the place the way you found it
	rm -rf ${RENDER_DIR} || true
	rm -rf ${VIDEO_DIR} || true
