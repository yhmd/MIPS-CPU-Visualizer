import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from simulator import MIPSCPU, REGISTER_NAMES, DEMO_SUM


class Visualizer:
    def __init__(self, root):
        self.root = root
        self.cpu = MIPSCPU()
        self.running = False
        self.pending = None
        self.loaded_source = None

        root.title("MIPS CPU Visualizer")
        root.geometry("1100x750")

        controls = ttk.Frame(root)
        controls.pack(fill="x", padx=10, pady=10)

        buttons = [
            ("Open file", self.open_file),
            ("Load code", self.load_code),
            ("Step", self.step),
            ("Run", self.run),
            ("Pause", self.pause),
            ("Reset", self.reset),
        ]

        for text, command in buttons:
            ttk.Button(
                controls, text=text, command=command
            ).pack(side="left", padx=3)

        self.status = tk.StringVar(value="Enter code, then Load code.")
        ttk.Label(
            root, textvariable=self.status,
            font=("Arial", 11)
        ).pack(anchor="w", padx=12)

        self.editor = tk.Text(
            root, height=13, font=("Consolas", 11),
            wrap="none", undo=True
        )
        self.editor.pack(fill="x", padx=10, pady=8)
        self.editor.insert("1.0", DEMO_SUM.strip())
        self.editor.tag_configure(
            "current", background="#cce8ff"
        )

        ttk.Label(
            root,
            text="Blue = next instruction | Yellow = changed value"
        ).pack(anchor="w", padx=12)

        panels = ttk.Panedwindow(root, orient="horizontal")
        panels.pack(
            fill="both", expand=True, padx=10, pady=8
        )

        register_panel = ttk.LabelFrame(
            panels, text="Registers"
        )
        memory_panel = ttk.LabelFrame(
            panels, text="Memory - written words"
        )
        panels.add(register_panel, weight=1)
        panels.add(memory_panel, weight=1)

        self.register_table = self.make_table(
            register_panel, ("Register", "Decimal", "Hex")
        )
        self.memory_table = self.make_table(
            memory_panel, ("Address", "Decimal", "Hex")
        )

        for i, name in enumerate(REGISTER_NAMES):
            self.register_table.insert(
                "", "end", iid=str(i),
                values=(f"${name}", 0, "0x00000000")
            )

        self.load_code()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def make_table(self, parent, columns):
        table = ttk.Treeview(
            parent, columns=columns, show="headings"
        )
        for column in columns:
            table.heading(column, text=column)
            table.column(column, width=140, anchor="center")

        scroll = ttk.Scrollbar(
            parent, orient="vertical", command=table.yview
        )
        table.configure(yscrollcommand=scroll.set)
        table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        table.tag_configure(
            "changed", background="#fff2a8"
        )
        return table

    def source(self):
        return self.editor.get("1.0", "end-1c")

    def open_file(self):
        self.pause()
        path = filedialog.askopenfilename(
            filetypes=[
                ("Assembly files", "*.asm"),
                ("Text files", "*.txt"),
                ("All files", "*.*"),
            ]
        )
        if not path:
            return

        try:
            with open(path, encoding="utf-8") as file:
                source = file.read()
        except (OSError, UnicodeError) as error:
            messagebox.showerror("File error", str(error))
            return

        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", source)
        self.load_code()

    def load_code(self):
        self.pause()
        candidate = MIPSCPU()
        source = self.source()

        try:
            candidate.load_program(source)
        except ValueError as error:
            self.status.set("Load failed - fix the code.")
            messagebox.showerror("Load error", str(error))
            return

        self.cpu = candidate
        self.loaded_source = source
        self.refresh("Loaded")

    def code_is_current(self):
        if self.source() != self.loaded_source:
            self.pause()
            self.status.set(
                "Code changed: click Load code before execution."
            )
            return False
        return True

    def execute_one(self):
        if not self.code_is_current() or self.cpu.finished:
            return False

        old_registers = self.cpu.registers.copy()
        old_memory = self.cpu.memory.copy()

        try:
            instruction = self.cpu.step()
        except ValueError as error:
            self.pause()
            self.status.set(f"Execution error: {error}")
            messagebox.showerror("Execution error", str(error))
            return False

        self.refresh(
            f"Executed: {instruction}",
            old_registers, old_memory
        )
        return True

    def step(self):
        self.pause()
        self.execute_one()

    def run(self):
        if self.running or not self.code_is_current():
            return
        if self.cpu.finished:
            return

        self.running = True
        self.tick()

    def tick(self):
        self.pending = None
        if not self.running:
            return

        if not self.execute_one() or self.cpu.finished:
            self.running = False
            return

        self.pending = self.root.after(100, self.tick)

    def pause(self):
        self.running = False
        if self.pending is not None:
            self.root.after_cancel(self.pending)
            self.pending = None

    def reset(self):
        self.pause()
        self.cpu.reset()
        self.refresh("Reset")

    def refresh(self, action, old_registers=None, old_memory=None):
        state = "Finished" if self.cpu.finished else "Ready"
        self.status.set(
            f"PC: 0x{self.cpu.pc:08X} | {state} | "
            f"Steps: {self.cpu.steps} | {action}"
        )

        self.editor.tag_remove("current", "1.0", "end")
        if not self.cpu.finished:
            index = (
                self.cpu.pc - self.cpu.TEXT_BASE
            ) // 4
            if 0 <= index < len(self.cpu.program):
                line = self.cpu.program[index]["line"]
                self.editor.tag_add(
                    "current", f"{line}.0", f"{line}.end"
                )
                self.editor.see(f"{line}.0")

        for i, value in enumerate(self.cpu.registers):
            changed = (
                old_registers is not None
                and old_registers[i] != value
            )
            self.register_table.item(
                str(i),
                values=(
                    f"${REGISTER_NAMES[i]}",
                    value,
                    f"0x{value & 0xFFFFFFFF:08X}",
                ),
                tags=("changed",) if changed else (),
            )

        for item in self.memory_table.get_children():
            self.memory_table.delete(item)

        for address, value in sorted(self.cpu.memory.items()):
            changed = (
                old_memory is not None
                and old_memory.get(address) != value
            )
            self.memory_table.insert(
                "", "end",
                values=(
                    f"{address} / 0x{address:08X}",
                    value,
                    f"0x{value & 0xFFFFFFFF:08X}",
                ),
                tags=("changed",) if changed else (),
            )

    def close(self):
        self.pause()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    Visualizer(root)
    root.mainloop()