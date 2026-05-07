from creakiwi.display import DisplayBuilder

d = DisplayBuilder.display()
lastWar = d.find_window_by_name("lastwar")
d.set_current_window(lastWar)