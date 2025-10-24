#!/usr/bin/env python3
"""
Video to GIF Converter
A clean, stable video-to-GIF converter with MessageBox confirmation
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import imageio
from PIL import Image, ImageTk
import threading
import os

class VideoToGifConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Video to GIF Converter")
        self.root.geometry("500x400")
        
        self.video_path = None
        self.video_cap = None
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        
        # Main frame
        main_frame = tk.Frame(self.root, bg='lightgray')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(main_frame, text="Video to GIF Converter", 
                              font=('Arial', 18, 'bold'), bg='lightgray')
        title_label.pack(pady=20)
        
        # Import button
        self.import_btn = tk.Button(main_frame, text="📁 Import Video", 
                                  command=self.import_video, font=('Arial', 14),
                                  bg='lightblue', fg='darkblue', width=20, height=2)
        self.import_btn.pack(pady=20)
        
        # Status button (shows current status)
        self.status_btn = tk.Button(main_frame, text="📊 Show Status", 
                                  command=self.show_status, font=('Arial', 12),
                                  bg='lightyellow', fg='darkgoldenrod', width=20, height=1)
        self.status_btn.pack(pady=10)
        
        # Convert button
        self.convert_btn = tk.Button(main_frame, text="🎬 Convert to GIF", 
                                   command=self.convert_video, font=('Arial', 14),
                                   bg='orange', fg='darkorange', width=20, height=2)
        self.convert_btn.pack(pady=20)
        
        # Initial status
        self.status = "Ready - No video loaded"
        
    def import_video(self):
        """Import video file and confirm with MessageBox"""
        print("🎬 Importing video...")
        
        file_path = filedialog.askopenfilename(
            title="Select Video File",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv")]
        )
        
        if file_path:
            print(f"📁 Selected file: {file_path}")
            self.video_path = file_path
            self.status = f"Video loaded: {os.path.basename(file_path)}"
            
            # Show confirmation with video details
            self.show_video_confirmation()
            print(f"✅ Video loaded successfully: {os.path.basename(file_path)}")
        else:
            print("❌ No file selected")
            messagebox.showwarning("Warning", "No video file selected")
            
    def show_video_confirmation(self):
        """Show video confirmation with details in MessageBox"""
        if not self.video_path:
            return
            
        try:
            # Get video info
            cap = cv2.VideoCapture(self.video_path)
            if cap.isOpened():
                frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                fps = cap.get(cv2.CAP_PROP_FPS)
                duration = frame_count / fps if fps > 0 else 0
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                
                video_info = f"""Video Successfully Loaded!

File: {os.path.basename(self.video_path)}
Dimensions: {width}x{height}
Frames: {frame_count}
FPS: {fps:.1f}
Duration: {duration:.1f} seconds

Ready to convert to GIF!"""
                
                messagebox.showinfo("Video Loaded", video_info)
                cap.release()
                print("✅ Video confirmation displayed")
                
        except Exception as e:
            error_msg = f"Error getting video info: {str(e)}"
            messagebox.showerror("Error", error_msg)
            print(f"❌ {error_msg}")
            
    def show_status(self):
        """Show current status in MessageBox"""
        print(f"🔍 Current status: {self.status}")
        messagebox.showinfo("Status", self.status)
        
    def convert_video(self):
        """Convert video to GIF using threading to prevent freezing"""
        if not self.video_path:
            messagebox.showerror("Error", "No video loaded!\n\nPlease import a video first.")
            return
            
        print("🎬 Converting video to GIF...")
        
        # Get output file
        output_path = filedialog.asksaveasfilename(
            title="Save GIF As",
            defaultextension=".gif",
            filetypes=[("GIF files", "*.gif")]
        )
        
        print(f"🔍 Output path selected: {output_path}")
        
        if output_path:
            # Disable convert button during conversion
            self.convert_btn.config(state='disabled', text="Converting...")
            self.status = "Converting video to GIF..."
            
            # Run conversion in separate thread
            thread = threading.Thread(target=self._convert_video_thread, args=(output_path,))
            thread.daemon = True
            thread.start()
            
    def _convert_video_thread(self, output_path):
        """Convert video in separate thread"""
        try:
            print(f"🎬 Starting conversion of: {self.video_path}")
            print(f"🎯 Output will be saved to: {output_path}")
            
            # Show progress message
            self.root.after(0, lambda: messagebox.showinfo("Converting", "Converting video to GIF...\n\nThis may take a moment..."))
            
            # Convert video to GIF
            cap = cv2.VideoCapture(self.video_path)
            
            if not cap.isOpened():
                raise Exception(f"Could not open video file: {self.video_path}")
            
            frames = []
            frame_count = 0
            
            print("📹 Reading video frames...")
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(frame_rgb)
                frame_count += 1
                
                if frame_count % 30 == 0:  # Print progress every 30 frames
                    print(f"📹 Processed {frame_count} frames...")
            
            cap.release()
            print(f"📹 Total frames processed: {frame_count}")
            
            if len(frames) == 0:
                raise Exception("No frames were read from the video file")
            
            # Save as GIF (limit frames to prevent hanging)
            max_frames = 100  # Limit to 100 frames to prevent hanging
            if len(frames) > max_frames:
                print(f"⚠️  Video has {len(frames)} frames, limiting to {max_frames} for GIF")
                frames = frames[::len(frames)//max_frames]  # Sample frames evenly
            
            print(f"💾 Saving {len(frames)} frames as GIF to: {output_path}")
            try:
                imageio.mimsave(output_path, frames, fps=10, duration=0.1)
                print(f"✅ GIF saved successfully to: {output_path}")
            except Exception as save_error:
                print(f"❌ Error during imageio.mimsave: {save_error}")
                # Try alternative method
                try:
                    print("🔄 Trying alternative save method...")
                    imageio.mimsave(output_path, frames, fps=5)
                    print(f"✅ GIF saved with alternative method to: {output_path}")
                except Exception as alt_error:
                    raise Exception(f"Both save methods failed. Original: {save_error}, Alternative: {alt_error}")
            
            # Verify file was created
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"✅ File verified: {output_path} ({file_size} bytes)")
            else:
                raise Exception(f"GIF file was not created at: {output_path}")
            
            # Update GUI in main thread
            self.root.after(0, lambda: self._conversion_complete(output_path))
            
        except Exception as e:
            error_msg = f"Error converting video: {str(e)}"
            print(f"❌ {error_msg}")
            self.root.after(0, lambda: self._conversion_error(error_msg))
            
    def _conversion_complete(self, output_path):
        """Handle conversion completion"""
        self.convert_btn.config(state='normal', text="🎬 Convert to GIF")
        self.status = f"GIF saved: {os.path.basename(output_path)}"
        messagebox.showinfo("Success", f"GIF saved successfully!\n\nLocation: {output_path}")
        print(f"✅ GIF saved successfully: {output_path}")
        
    def _conversion_error(self, error_msg):
        """Handle conversion error"""
        self.convert_btn.config(state='normal', text="🎬 Convert to GIF")
        self.status = "Conversion failed"
        messagebox.showerror("Error", error_msg)
        print(f"❌ {error_msg}")

def main():
    print("🚀 Starting Video to GIF Converter...")
    try:
        root = tk.Tk()
        print("✅ Tkinter window created successfully")
        app = VideoToGifConverter(root)
        print("✅ Application initialized, starting main loop...")
        root.mainloop()
        print("✅ Application closed normally")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
