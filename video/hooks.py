"""hook_box.html: the opening, page 4's shape folding into a box (run after hook.py: ../.venv/bin/python hooks.py)."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# hook.html with its own timing and captions
A = open("hook.html").read() if os.path.exists("hook.html") else None
A = A.replace("[3,7.6,'What if nobody told you the rules?'],[12.4,17,'There is a message hidden in this puzzle.']",
              "[1.2,4.8,'Does this look like anything to you?'],[11.8,15,'Look again.']")
A = A.replace("(t-5)/6.5", "(t-4.6)/6.2").replace("Math.max(0,t-10)*.38", "2*Math.PI*ease(clamp((t-9.8)/4.4))").replace("play(17)", "play(15)")
D = A.replace("[1.2,4.8,'Does this look like anything to you?'],[11.8,15,'Look again.']",
              "[1,5.4,'A trading firm published a puzzle.'],[6.2,9.6,'With no rules.'],[10.9,15,'For fun.']")
open("hook_box.html", "w").write(D)
