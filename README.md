# action-timeline-sync

Blender extension (`4.2.0+`, including 5.x) that syncs `scene.frame_start` and `scene.frame_end` (and optionally `scene.frame_current`) to the active object's current Action.

## Features

- **Auto Sync toggle** per Scene to pause syncing while scrubbing, laying out, or rendering.
- **Manual Sync Now** operator (`sync.action_timeline`) that works even when Auto Sync is turned off.
- **Optional playhead jump** (disabled by default) to move `scene.frame_current` to the Action's start frame on sync.
- **Compact header controls** in the Timeline, Dope Sheet, and NLA headers with a popover for settings and active Action readout.
- **Cross-version safe** across Blender 4.2 through 5.x, including feature detection for slotted Actions and Timeline header layout differences.
- **Safe handler lifecycle** with re-entrancy guards, `@persistent` `load_post` reset, Undo/Redo state reset, handler deduplication, and full cleanup on disable/uninstall.

## Installation

### Option 1: Install from Release

1. Download the latest `.zip` archive from the [Releases](https://github.com/0xd34db8/action-timeline-sync/releases) page.
2. In Blender, open **Edit > Preferences > Get Extensions > Install from Disk...** and select the downloaded `.zip` archive.
3. Enable **Action Timeline Sync**.

### Option 2: Build from Source

1. Clone this repository.
2. From the repository root, run:
   `blender --command extension build`
3. In Blender, open **Edit > Preferences > Get Extensions > Install from Disk...** and select the generated `.zip` archive.
4. Enable **Action Timeline Sync**.

## Controls

In the Timeline, Dope Sheet, or NLA header:

- **Auto Sync toggle** (Action icon): enable or pause automatic syncing for the current Scene.
- **Sync Now** (Refresh icon): immediately sync the Scene frame range to the active object's Action.
- **Settings popover** (dropdown arrow): toggle Auto Sync and Jump Playhead, trigger Sync Now, and inspect the active Action's frame range.

## Usage

- With **Auto Sync** enabled (default), selecting an object or switching its Action automatically updates `scene.frame_start` and `scene.frame_end`. If the Action has **Manual Frame Range** enabled, those bounds are used; otherwise its keyframe range is used.
- Click the **Auto Sync** toggle in the header to pause syncing while scrubbing, laying out scenes, or rendering. Re-enabling it immediately syncs to the active object's Action.
- Click **Sync Now** (`sync.action_timeline`) to force a one-off sync even when Auto Sync is paused.
- Open the header **settings popover** to enable **Jump Playhead** (off by default), which moves `scene.frame_current` to the Action's start frame whenever syncing runs.
- Opening another `.blend` file or performing Undo/Redo automatically resets cached sync state so subsequent syncs stay accurate.
