import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np

import session4
import session5
import session6
import session7


class ImageProcessingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Multimedia & Image Processing Studio")
        self.root.geometry("1480x840")
        self.root.minsize(1200, 720)
        self.root.configure(bg="#0b1120")

        self.image_path = None
        self.original_rgb = None
        self.original_bgr = None
        self.last_result_arr = None
        self.last_result_title = "Processed Result"
        self.current_op = None
        self.op_buttons = {}
        self.param_vars = {}

        self._build_layout()

    def _build_layout(self):
        # Top Header Bar
        top_bar = tk.Frame(self.root, bg="#111827", padx=16, pady=10)
        top_bar.pack(fill=tk.X)

        brand_box = tk.Frame(top_bar, bg="#111827")
        brand_box.pack(side=tk.LEFT)

        tk.Label(
            brand_box,
            text="DIP Studio",
            bg="#111827",
            fg="#38bdf8",
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w")

        tk.Label(
            brand_box,
            text="Digital Image Processing Workbench",
            bg="#111827",
            fg="#64748b",
            font=("Segoe UI", 8),
        ).pack(anchor="w")

        actions_box = tk.Frame(top_bar, bg="#111827")
        actions_box.pack(side=tk.LEFT, padx=(24, 0))

        tk.Button(
            actions_box,
            text="Upload Image",
            command=self.upload_image,
            bg="#2563eb",
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT,
            padx=14,
            pady=7,
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.download_btn = tk.Button(
            actions_box,
            text="Download",
            command=self.download_result,
            bg="#0284c7",
            fg="#ffffff",
            activebackground="#0369a1",
            activeforeground="#ffffff",
            font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT,
            padx=14,
            pady=7,
            cursor="hand2",
            state=tk.DISABLED,
        )
        self.download_btn.pack(side=tk.LEFT)

        self.path_label = tk.Label(
            top_bar,
            text="No image loaded",
            bg="#111827",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            padx=14,
        )
        self.path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, anchor="w")

        self.dims_label = tk.Label(
            top_bar,
            text="Resolution: --",
            bg="#1e293b",
            fg="#38bdf8",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=5,
        )
        self.dims_label.pack(side=tk.RIGHT)

        # Main 3-Column Workspace
        main_frame = tk.Frame(self.root, bg="#0b1120")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(10, 6))

        # Left Sidebar: Sessions & Operations
        sidebar_container = tk.Frame(main_frame, bg="#111827", width=260)
        sidebar_container.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        sidebar_container.pack_propagate(False)

        tk.Label(
            sidebar_container,
            text="OPERATIONS",
            bg="#111827",
            fg="#64748b",
            font=("Segoe UI", 8, "bold"),
            anchor="w",
            padx=14,
            pady=10,
        ).pack(fill=tk.X)

        canvas_nav = tk.Canvas(sidebar_container, bg="#111827", highlightthickness=0)
        scrollbar_nav = tk.Scrollbar(sidebar_container, orient=tk.VERTICAL, command=canvas_nav.yview)
        self.nav_frame = tk.Frame(canvas_nav, bg="#111827")

        self.nav_frame.bind(
            "<Configure>",
            lambda e: canvas_nav.configure(scrollregion=canvas_nav.bbox("all")),
        )
        canvas_nav.create_window((0, 0), window=self.nav_frame, anchor="nw", width=242)
        canvas_nav.configure(yscrollcommand=scrollbar_nav.set)

        canvas_nav.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_nav.pack(side=tk.RIGHT, fill=tk.Y)

        self._populate_sections()

        # Center Canvas: Side-by-Side Comparison Card
        display_card = tk.Frame(main_frame, bg="#111827", padx=14, pady=12)
        display_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        preview_header = tk.Frame(display_card, bg="#111827")
        preview_header.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            preview_header,
            text="Side-by-Side Comparison",
            bg="#111827",
            fg="#f8fafc",
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.LEFT)

        self.output_meta_label = tk.Label(
            preview_header,
            text="",
            bg="#111827",
            fg="#94a3b8",
            font=("Segoe UI", 9),
        )
        self.output_meta_label.pack(side=tk.RIGHT)

        comparison_grid = tk.Frame(display_card, bg="#111827")
        comparison_grid.pack(fill=tk.BOTH, expand=True)
        comparison_grid.columnconfigure(0, weight=1, uniform="preview")
        comparison_grid.columnconfigure(1, weight=1, uniform="preview")
        comparison_grid.rowconfigure(0, weight=1)

        # Left Pane: Original Image
        orig_box = tk.Frame(comparison_grid, bg="#090d16", padx=8, pady=8)
        orig_box.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        self.orig_title_label = tk.Label(
            orig_box,
            text="Original Image",
            bg="#090d16",
            fg="#38bdf8",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        )
        self.orig_title_label.pack(fill=tk.X, pady=(0, 6))

        self.orig_preview_label = tk.Label(
            orig_box,
            text="Upload an image to view original.",
            bg="#060911",
            fg="#64748b",
            font=("Segoe UI", 9),
        )
        self.orig_preview_label.pack(fill=tk.BOTH, expand=True)

        # Right Pane: Processed Result
        res_box = tk.Frame(comparison_grid, bg="#090d16", padx=8, pady=8)
        res_box.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        self.result_title = tk.Label(
            res_box,
            text="Processed Result",
            bg="#090d16",
            fg="#4ade80",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        )
        self.result_title.pack(fill=tk.X, pady=(0, 6))

        self.image_preview_label = tk.Label(
            res_box,
            text="Choose an operation and click Convert.",
            bg="#060911",
            fg="#64748b",
            font=("Segoe UI", 9),
        )
        self.image_preview_label.pack(fill=tk.BOTH, expand=True)

        # Right Sidebar: Controls & Convert Button
        controls_panel = tk.Frame(main_frame, bg="#111827", width=305, padx=14, pady=12)
        controls_panel.pack(side=tk.RIGHT, fill=tk.Y)
        controls_panel.pack_propagate(False)

        tk.Label(
            controls_panel,
            text="PARAMETERS",
            bg="#111827",
            fg="#64748b",
            font=("Segoe UI", 8, "bold"),
            anchor="w",
        ).pack(fill=tk.X)

        self.selected_op_banner = tk.Label(
            controls_panel,
            text="No operation selected",
            bg="#1e293b",
            fg="#38bdf8",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=10,
            pady=8,
        )
        self.selected_op_banner.pack(fill=tk.X, pady=(6, 10))

        self.controls_body = tk.Frame(controls_panel, bg="#111827")
        self.controls_body.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            self.controls_body,
            text="Select an operation from the left sidebar to customize its values.",
            bg="#111827",
            fg="#94a3b8",
            font=("Segoe UI", 9),
            wraplength=270,
            justify="left",
        ).pack(anchor="w", pady=4)

        self.convert_btn = tk.Button(
            controls_panel,
            text="Convert",
            command=self.apply_conversion,
            bg="#16a34a",
            fg="#ffffff",
            activebackground="#15803d",
            activeforeground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=14,
            pady=9,
            cursor="hand2",
            state=tk.DISABLED,
        )
        self.convert_btn.pack(fill=tk.X, pady=(12, 0))

        # Bottom Status Bar
        status_bar = tk.Frame(self.root, bg="#0f172a", padx=14, pady=5)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_label = tk.Label(
            status_bar,
            text="Ready",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 8),
            anchor="w",
        )
        self.status_label.pack(side=tk.LEFT)

    def _set_status(self, text):
        self.status_label.config(text=text)

    def _add_section_header(self, title):
        tk.Label(
            self.nav_frame,
            text=title,
            bg="#111827",
            fg="#38bdf8",
            font=("Segoe UI", 8, "bold"),
            anchor="w",
            padx=12,
            pady=6,
        ).pack(fill=tk.X, pady=(8, 2))

    def _add_op_button(self, text, op_key):
        btn = tk.Button(
            self.nav_frame,
            text=f"  {text}",
            command=lambda k=op_key: self.select_operation(k),
            bg="#1e293b",
            fg="#e2e8f0",
            activebackground="#2563eb",
            activeforeground="#ffffff",
            font=("Segoe UI", 9),
            anchor="w",
            relief=tk.FLAT,
            padx=12,
            pady=7,
            cursor="hand2",
        )
        btn.pack(fill=tk.X, padx=10, pady=2)
        self.op_buttons[op_key] = (btn, text)

    def _highlight_op_button(self, active_key):
        for key, (btn, _) in self.op_buttons.items():
            if key == active_key:
                btn.config(bg="#2563eb", fg="#ffffff", font=("Segoe UI", 9, "bold"))
            else:
                btn.config(bg="#1e293b", fg="#e2e8f0", font=("Segoe UI", 9))

    def _populate_sections(self):
        self._add_section_header("SESSION 4 • DIGITAL IMAGES")
        self._add_op_button("Color → Grayscale", "grayscale")
        self._add_op_button("Grayscale → Binary", "binary")
        self._add_op_button("Resize", "resize")
        self._add_op_button("Rotate", "rotate")
        self._add_op_button("Cropping", "crop")

        self._add_section_header("SESSION 5 • HISTOGRAM")
        self._add_op_button("RGB Histogram", "histogram")

        self._add_section_header("SESSION 6 • COLOR MODELS")
        self._add_op_button("RGB → CMY", "rgb_to_cmy")
        self._add_op_button("RGB → CMYK", "rgb_to_cmyk")
        self._add_op_button("BGR → HSV", "bgr_to_hsv")

        self._add_section_header("SESSION 7 • QUANTIZATION")
        self._add_op_button("Quantization", "quantization")

    def upload_image(self):
        file_path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("All Files", "*.*"),
            ],
        )
        if not file_path:
            return

        data = np.fromfile(file_path, dtype=np.uint8)
        bgr = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if bgr is None:
            messagebox.showerror("Error", "Error: image not found! Check the path.")
            return

        self.image_path = file_path
        self.original_bgr = bgr
        self.original_rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        self.last_result_arr = None
        self.path_label.config(text=os.path.basename(file_path))

        h, w, _ = self.original_rgb.shape
        self.dims_label.config(text=f"Resolution: {w} × {h} px")
        self._render_to_label(self.original_rgb, self.orig_preview_label, max_w=390, max_h=540)
        self.orig_title_label.config(text=f"Original Image ({w}×{h})")

        self.image_preview_label.config(
            image="",
            text="Choose an operation and click Convert.",
        )
        self.image_preview_label.image = None
        self.result_title.config(text="Processed Result")
        self.output_meta_label.config(text="")
        self.download_btn.config(state=tk.DISABLED)
        self._set_status(f"Loaded image: {file_path}")

        if self.current_op:
            self.select_operation(self.current_op)

    def _clear_controls(self):
        for widget in self.controls_body.winfo_children():
            widget.destroy()
        self.param_vars.clear()

    def _add_entry(self, label_text, key, default_val):
        tk.Label(
            self.controls_body,
            text=label_text,
            bg="#111827",
            fg="#e2e8f0",
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill=tk.X, pady=(6, 2))

        var = tk.StringVar(value=str(default_val))
        entry = tk.Entry(
            self.controls_body,
            textvariable=var,
            bg="#090d16",
            fg="#f8fafc",
            insertbackground="#f8fafc",
            relief=tk.FLAT,
            font=("Segoe UI", 9),
        )
        entry.pack(fill=tk.X, ipady=5)
        self.param_vars[key] = var

    def _add_scale(self, label_text, key, from_, to_, resolution, default_val):
        tk.Label(
            self.controls_body,
            text=label_text,
            bg="#111827",
            fg="#e2e8f0",
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill=tk.X, pady=(6, 0))

        var = tk.DoubleVar(value=float(default_val))
        scale = tk.Scale(
            self.controls_body,
            variable=var,
            from_=from_,
            to=to_,
            resolution=resolution,
            orient=tk.HORIZONTAL,
            bg="#111827",
            fg="#f8fafc",
            highlightthickness=0,
            troughcolor="#090d16",
            activebackground="#2563eb",
        )
        scale.pack(fill=tk.X)
        self.param_vars[key] = var

    def _add_radio(self, label_text, key, options, default_val):
        tk.Label(
            self.controls_body,
            text=label_text,
            bg="#111827",
            fg="#e2e8f0",
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill=tk.X, pady=(6, 2))

        var = tk.StringVar(value=default_val)
        for text, val in options:
            tk.Radiobutton(
                self.controls_body,
                text=text,
                variable=var,
                value=val,
                bg="#111827",
                fg="#cbd5e1",
                selectcolor="#090d16",
                activebackground="#111827",
                activeforeground="#ffffff",
                font=("Segoe UI", 9),
                anchor="w",
            ).pack(fill=tk.X, pady=1)
        self.param_vars[key] = var

    def select_operation(self, op_key):
        self.current_op = op_key
        self._highlight_op_button(op_key)
        self._clear_controls()
        self.convert_btn.config(state=tk.NORMAL)

        _, op_label = self.op_buttons.get(op_key, (None, op_key))
        self.selected_op_banner.config(text=op_label.strip())

        h, w = (
            (self.original_rgb.shape[0], self.original_rgb.shape[1])
            if self.original_rgb is not None
            else (400, 400)
        )

        if op_key == "grayscale":
            self._add_radio(
                "Grayscale Method:",
                "method",
                [("Weighted (OpenCV RGB2GRAY)", "weighted"), ("Average (R+G+B)/3", "average")],
                "weighted",
            )
        elif op_key == "binary":
            self._add_scale("Threshold Value:", "thresh", 0, 255, 1, 128)
            self._add_entry("Max Value (White):", "max_val", 255)
        elif op_key == "resize":
            self._add_entry("Width (px):", "width", max(1, w // 2))
            self._add_entry("Height (px):", "height", max(1, h // 2))
        elif op_key == "rotate":
            self._add_radio(
                "Rotation Angle:",
                "angle",
                [("90° Counter-Clockwise", "90_ccw"), ("90° Clockwise", "90_cw"), ("180°", "180")],
                "90_ccw",
            )
        elif op_key == "crop":
            tk.Label(
                self.controls_body,
                text=f"Bounds: X [0..{w}], Y [0..{h}]",
                bg="#111827",
                fg="#38bdf8",
                font=("Segoe UI", 8),
                anchor="w",
            ).pack(fill=tk.X, pady=(2, 4))
            self._add_entry("X Start (x1):", "x1", min(50, max(0, w // 4)))
            self._add_entry("X End (x2):", "x2", min(w, max(10, w // 2)))
            self._add_entry("Y Start (y1):", "y1", min(50, max(0, h // 4)))
            self._add_entry("Y End (y2):", "y2", min(h, max(10, h // 2)))
        elif op_key == "histogram":
            tk.Label(
                self.controls_body,
                text="Plots Red, Green, and Blue pixel distribution. Click Convert to open chart.",
                bg="#111827",
                fg="#cbd5e1",
                font=("Segoe UI", 9),
                wraplength=270,
                justify="left",
            ).pack(anchor="w", pady=4)
        elif op_key in ("rgb_to_cmy", "rgb_to_cmyk", "bgr_to_hsv"):
            tk.Label(
                self.controls_body,
                text="Ready to convert color space. Click Convert to apply.",
                bg="#111827",
                fg="#cbd5e1",
                font=("Segoe UI", 9),
                wraplength=270,
                justify="left",
            ).pack(anchor="w", pady=4)
        elif op_key == "quantization":
            self._add_scale("Bits per Channel:", "bits", 1, 8, 1, 3)

    def _check_loaded(self):
        if self.image_path is None or self.original_bgr is None:
            messagebox.showwarning("Warning", "Please upload an image first.")
            return False
        return True

    def apply_conversion(self):
        if not self._check_loaded() or not self.current_op:
            return

        try:
            op = self.current_op
            if op == "grayscale":
                method = self.param_vars["method"].get()
                res = session4.to_grayscale(self.image_path, method=method, show_plot=False)
                self.display_array(res, title=f"Grayscale ({method})")

            elif op == "binary":
                thresh = int(float(self.param_vars["thresh"].get()))
                max_val = int(float(self.param_vars["max_val"].get()))
                res = session4.to_binary(self.image_path, thresh=thresh, max_val=max_val, show_plot=False)
                self.display_array(res, title=f"Binary (thresh={thresh})")

            elif op == "resize":
                width = int(float(self.param_vars["width"].get()))
                height = int(float(self.param_vars["height"].get()))
                res = session4.resize_image(self.image_path, width=width, height=height, show_plot=False)
                self.display_array(res, title=f"Resize ({width}×{height})")

            elif op == "rotate":
                angle = self.param_vars["angle"].get()
                res = session4.rotate_image(self.image_path, angle=angle, show_plot=False)
                self.display_array(res, title=f"Rotate ({angle})")

            elif op == "crop":
                x1 = int(float(self.param_vars["x1"].get()))
                x2 = int(float(self.param_vars["x2"].get()))
                y1 = int(float(self.param_vars["y1"].get()))
                y2 = int(float(self.param_vars["y2"].get()))
                res = session4.crop_image(self.image_path, y1=y1, y2=y2, x1=x1, x2=x2, show_plot=False)
                if res is None or res.size == 0:
                    messagebox.showwarning("Notice", "Invalid crop range or empty region.")
                    return
                self.display_array(res, title=f"Crop X[{x1}:{x2}], Y[{y1}:{y2}]")

            elif op == "histogram":
                self._set_status("Displaying RGB Histogram...")
                session5.show_histogram(self.image_path, show_plot=True)
                self.result_title.config(text="RGB Histogram")
                self.output_meta_label.config(text="Matplotlib Window")
                self._set_status("RGB Histogram displayed")

            elif op == "rgb_to_cmy":
                res = session6.rgb_to_cmy(self.image_path, show_plot=False)
                self.display_array(res, title="RGB → CMY")

            elif op == "rgb_to_cmyk":
                res = session6.rgb_to_cmyk(self.image_path, show_plot=False)
                self.display_array(res, title="RGB → CMYK")

            elif op == "bgr_to_hsv":
                res = session6.bgr_to_hsv(self.image_path, show_plot=False)
                self.display_array(res, title="BGR → HSV")

            elif op == "quantization":
                bits = int(float(self.param_vars["bits"].get()))
                res = session7.quantize_single_bits(self.image_path, bits=bits, show_plot=False)
                self.display_array(res, title=f"Quantization ({bits}-bit)")

        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numbers in all parameter fields.")
        except Exception as e:
            messagebox.showerror("Execution Error", f"Something went wrong:\n{e}")

    def _normalize_to_uint8(self, arr):
        if arr.dtype == np.uint8:
            return arr
        arr_min, arr_max = float(arr.min()), float(arr.max())
        if arr_max <= 1.0 and arr_min >= 0.0:
            return np.round(arr * 255.0).astype(np.uint8)
        if arr_max > arr_min:
            return np.round((arr - arr_min) / (arr_max - arr_min) * 255.0).astype(np.uint8)
        return np.zeros_like(arr, dtype=np.uint8)

    def _to_pil_image(self, arr_disp):
        if arr_disp.ndim == 2:
            return Image.fromarray(arr_disp, mode="L")
        if arr_disp.shape[2] == 4:
            return Image.fromarray(arr_disp, mode="RGBA").convert("RGB")
        return Image.fromarray(arr_disp, mode="RGB")

    def _render_to_label(self, arr_disp, label_widget, max_w=390, max_h=540):
        pil_img = self._to_pil_image(arr_disp)
        w, h = pil_img.size
        scale = min(max_w / max(w, 1), max_h / max(h, 1), 1.0)
        new_w, new_h = max(1, int(w * scale)), max(1, int(h * scale))
        pil_resized = pil_img.resize((new_w, new_h), Image.Resampling.LANCZOS)

        tk_img = ImageTk.PhotoImage(pil_resized)
        label_widget.config(image=tk_img, text="")
        label_widget.image = tk_img
        return pil_img

    def display_array(self, arr, title="Result", can_download=True):
        if arr is None:
            return

        arr_disp = self._normalize_to_uint8(arr)
        self.last_result_arr = arr_disp
        self.last_result_title = title
        self.result_title.config(text=title)

        pil_img = self._render_to_label(arr_disp, self.image_preview_label, max_w=390, max_h=540)
        w, h = pil_img.size
        self.output_meta_label.config(text=f"Output: {w} × {h} px • {pil_img.mode}")

        self.download_btn.config(state=tk.NORMAL if can_download else tk.DISABLED)
        self._set_status(f"Applied: {title}")

    def download_result(self):
        if self.last_result_arr is None:
            messagebox.showwarning("Warning", "No processed image available to download.")
            return

        safe_name = "".join(
            ch if ch.isalnum() or ch in ("_", "-") else "_"
            for ch in self.last_result_title.lower()
        ).strip("_") or "result"

        save_path = filedialog.asksaveasfilename(
            title="Save Output Image",
            initialfile=f"{safe_name}.png",
            defaultextension=".png",
            filetypes=[
                ("PNG Image", "*.png"),
                ("JPEG Image", "*.jpg *.jpeg"),
                ("BMP Image", "*.bmp"),
                ("WEBP Image", "*.webp"),
            ],
        )
        if not save_path:
            return

        try:
            pil_img = self._to_pil_image(self.last_result_arr)
            ext = os.path.splitext(save_path)[1].lower()
            if ext in (".jpg", ".jpeg") and pil_img.mode != "RGB":
                pil_img = pil_img.convert("RGB")

            pil_img.save(save_path)
            self._set_status(f"Saved image to: {save_path}")
            messagebox.showinfo("Saved", f"Image saved successfully:\n{save_path}")
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save image:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ImageProcessingGUI(root)
    root.mainloop()
