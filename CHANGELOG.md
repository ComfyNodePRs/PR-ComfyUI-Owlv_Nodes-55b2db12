# Changelog

## [1.3.0] - 2025-11-10

### Added
- 🧩 `/owlv/list_subfolders` API endpoint for dynamic folder discovery.
- 🖥️ Frontend companion script (`web/save_image_dir.js`) that injects a synced subfolder picker and refresh button.

### Changed
- ⚙️ Sanitised subfolder handling is now centralised in Python while the picker is managed purely on the web side.
- 📦 Updated packaging metadata so the web assets ship with the node.

---

## [1.1.0] - 2025-10-16

### Added
- ✨ Panel preview support when using custom paths
- 🔄 Automatic cleanup of temporary preview files
- 📝 README.txt in temporary folder to explain its purpose
- 📖 Comprehensive documentation about temporary preview mechanism

### Fixed
- 🐛 Fixed issue where images saved to custom paths were not visible in the node panel
- 🔧 Improved error handling for directory creation

### Technical Details
- When custom path is enabled, images are now saved to both:
  1. Custom path (main file)
  2. `output/save_image_dir_temp/` (temporary copy for preview)
- Temporary files are automatically cleaned on each run
- Last run's images remain in temp folder for reference

---

## [1.0.0] - 2025-10-16

### Initial Release
- 🎉 First release of Save Image (Dir) node
- ✅ Support for custom export paths (absolute path)
- ✅ Optional enable/disable switch
- ✅ Full compatibility with official save_image node
- ✅ PNG metadata support (prompt, workflow)
- ✅ Automatic directory creation
- ✅ File name conflict resolution

