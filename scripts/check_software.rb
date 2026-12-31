# Run before publishing a new entry. Each project needs a visual even without video.
require "yaml"

Dir.chdir(File.expand_path("..", __dir__))
ids = YAML.load_file("_data/publications.yml").map { |paper| paper.fetch("id") }
entries = YAML.load_file("_data/software.yml")
entries.each do |entry|
  id = entry.fetch("id")
  abort "Duplicate publication or release: #{id}" if ids.include?(id)
  ids << id
  abort "Missing visual description: #{id}" if entry.fetch("alt", "").strip.empty?
  abort "Missing image height: #{id}" unless entry.fetch("image_height", 0).positive?
  files = ["media/#{id}.webp"]
  files << "media/#{id}.mp4" if entry["video"]
  if entry["themed"]
    abort "Themed entry needs a video: #{id}" unless entry["video"]
    files += ["media/#{id}-dark.webp", "media/#{id}-dark.mp4"]
  end
  files.each { |file| abort "Missing visual: #{file}" unless File.size?(file) }
end
puts "Checked #{entries.size} software entries"
