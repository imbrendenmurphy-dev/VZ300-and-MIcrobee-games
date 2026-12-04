"""Generate the bitmap expansion table and a hand-drawn 3x5 cockpit font."""
from pathlib import Path

GLYPHS = {
    "A":"25755","B":"65656","C":"34443","D":"65556","E":"74647","F":"74644",
    "G":"34553","H":"55755","I":"72227","J":"11152","K":"55655","L":"44447",
    "M":"57755","N":"57775","O":"25552","P":"65644","Q":"25573","R":"65655",
    "S":"34216","T":"72222","U":"55557","V":"55552","W":"55775","X":"55255",
    "Y":"55222","Z":"71247","0":"75557","1":"26227","2":"61247","3":"61216",
    "4":"55711","5":"74616","6":"34752","7":"71122","8":"25252","9":"25716",
    "-":"00700",".":"00002","/":"11244",":":"02020","?":"61202","!":"22202",
    "+":"02720","*":"05250","(":"12421",")":"42124","'":"22000",",":"00024",
}

# Three by four, for the gauges' labels: five rows would not fit.
PANEL = {"S":"3636","P":"7574","H":"5755","E":"7647","N":"5775","L":"4447",
         "F":"7464","U":"5557","C":"7447","T":"7222","M":"7755","Y":"5522"}

def emit(path):
    lines = []
    def table(name, values):
        lines.extend(["        align 256", name + ":"])
        for i in range(0, len(values), 16):
            lines.append("        db " + ",".join(map(str, values[i:i+16])))
    palette = [2,0,3,3,0,1,1,1]  # the blue VDG colour is the space background
    # Blue belongs to space. Solid and patterned materials share the
    # same raster path, and the tips of thin crescents retain primary ink.
    surfaces = {
        2: (3, 1, (0b1000, 0b0010)),  # volcanic: red, sparse yellow flecks
        3: (3, 0, (0b0000, 0b1111)),  # gas giant: red and green bands
        4: (0, 0, (0b0000, 0b0000)),  # jungle: solid green
        5: (0, 1, (0b0100, 0b0001)),  # ocean: green with yellow highlights
        6: (1, 3, (0b0101, 0b0010)),  # desert: yellow with red stippling
        7: (1, 1, (0b0000, 0b0000)),  # ice: solid bright yellow
    }
    # Coordinates used for navigation and clipping are independent of the
    # packed VDG pixels. Lines interpolate between the mapped endpoints.
    native = []
    def lut(name, values):
        native.append(name + ":")
        for i in range(0,len(values),16):
            native.append("        db "+",".join(map(str,values[i:i+16])))
    native.append("        align 256")
    lut("screen_x",[round(x*127/79) for x in range(80)]+[128])
    lut("pixel_masks",[192,48,12,3])
    lut("left_masks",[255,63,15,3])
    lut("right_masks",[192,240,252,255])
    lut("line_inks",[c*85 for c in palette])
    native.append("        align 256")
    lut("flight_y",[6+round(y*36/35) for y in range(36)]+[43])
    lut("chart_y",list(range(37)))
    pens=[]
    for body in range(8):
        primary,accent,pattern=surfaces.get(body,(2,2,(0,0)))
        for mask in pattern:
            pens.append(sum((accent if mask & (8>>x) else primary)<<(6-2*x)
                            for x in range(4)))
    lut("surface_inks",pens)
    lut("span_pats",[0]*4)      # (written by the game)
    lut("part_inks",[0,0x55,0,0xff])   # a ship's own colour (written), yellow, green, red
    # Four shades of each ship colour (green, yellow, -, red) for filled faces, darkest
    # first, as patterns for even and odd rows; then the panels: yellow, green, a hole.
    G,Y,B,R = range(4)
    mix = lambda a,b: (a<<6|b<<4|a<<2|b, b<<6|a<<4|b<<2|a)
    part = lambda a,b: (a<<6|a<<4|a<<2|b, a<<6|b<<4|a<<2|a)    # a quarter of b
    shades = [[mix(G,B),part(G,B),mix(G,G),mix(G,Y)], [mix(G,B),mix(G,G),mix(G,Y),mix(Y,Y)],
              [mix(B,B)]*4, [mix(R,B),part(R,B),mix(R,R),mix(R,Y)]]
    native.append("        align 64")
    lut("SHADES",[v for ship in shades for pair in ship for v in pair])
    lut("PANELS",[*mix(Y,Y),*mix(G,G),*mix(B,B)])
    # The console: a solid green dashboard under a bright edge, the instruments sunk into it.
    G,Y,B,R = range(4)
    panel = [[G]*128 for _ in range(21)]
    panel[0] = [Y]*128
    for right,labels in [(0,("SP","SH","EN","LS")),(1,("FU","CT","MS","HY"))]:
        for k,label in enumerate(labels):       # a sixteen-pixel bar in a slot, its name outside
            y, slot, text = 1+k*5, (9,101)[right], (1,120)[right]
            for dy in range(4):
                for x in range(slot,slot+18):
                    panel[y+dy][x] = B
            for n,ch in enumerate(label):
                for dy,row in enumerate(PANEL[ch]):
                    for dx in range(3):
                        if int(row) & (4>>dx):
                            panel[y+dy][text+4*n+dx] = B
    def sink(inside, box):                      # a hole with a yellow rim
        for y in range(1,21):
            for x in range(*box):
                if inside(x,y):
                    edge = not all(inside(x+dx,y+dy) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))
                    panel[y][x] = Y if edge else B
    sink(lambda x,y: abs((x-56)/25.5)**3.2 + abs((y-10.5)/9)**3.2 <= 1, (30,83))
    sink(lambda x,y: ((x-91.5)*2)**2 + ((y-10.5)*3)**2 <= 15.2**2, (83,101))
    for x in range(36,78,4):                    # the scanner's plane, and what the view takes in
        panel[11][x] = G
    for k in range(2,8):
        panel[11-k][56-2*k] = panel[11-k][56+2*k] = G
    for y in (14,17):
        panel[y][56] = G
    panel[10][56] = panel[11][55] = panel[11][56] = panel[11][57] = Y      # us
    for x,y in ((91,8),(92,8),(91,13),(92,13),(88,10),(88,11),(95,10),(95,11)):
        panel[y][x] = G                         # the dial's bull's-eye
    path.with_name("native.inc").write_text("\n".join(native)+"\n")
    native.clear()                      # the cockpit: upper bank 0
    lut("cockpit_bezel",[sum(row[x+j]<<(6-2*j) for j in range(4))
                        for row in panel for x in range(0,128,4)])
    path.with_name("bezel.inc").write_text("\n".join(native)+"\n")
    # Title lettering, drawn into the VDG's native packed pixels.
    logo = [[2]*128 for _ in range(16)]
    for x,y in [(3,4),(14,10),(110,12),(120,3),(123,13)]:
        logo[y][x]=0
    caps = [
        ["01110","11011","11011","11111","11011","11011","11011"],
        ["11110","11011","11011","11110","11100","11010","11011"],
        ["01111","11000","11000","11011","11001","11001","01111"],
        ["01110","11011","11011","11011","11011","11011","01110"],
        ["01111","11000","11000","01110","00011","00011","11110"],
        ["11011","11011","01010","01110","00100","00100","00100"],
    ]
    for i,letter in enumerate(caps):
        for y,row in enumerate(letter):
            for x,pixel in enumerate(row):
                if pixel=="1":
                    for dy in range(2):
                        for dx in range(2):
                            xx=25+i*13+x*2+dx+(6-y)//3
                            yy=y*2+dy
                            logo[yy+2][xx+1]=3
                            logo[yy+1][xx]=1
    table("title_logo",[sum(row[x+j]<<(6-2*j) for j in range(4))
                        for row in logo for x in range(0,128,4)])
    chars = [0]*256
    for i,c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ",1):
        chars[i] = ord(c)&63
        chars[128+i] = ord(c)&63
    for i in range(10): chars[32+i] = 48+i
    # Reverse the ASCII-to-display table for punctuation used by menus.
    for code,c in zip([97,98,99,100,101,102,103,104,105,107,106,47,42,46,45],
                      "!\"#$%&'()*+,-./"):
        chars[code]=ord(c)&63
    for code,c in {0x49:"?",0x4f:":",0x50:"^",0x51:"<",0x57:">",0x2b:"=",0x2c:";"}.items():
        chars[code]=ord(c)&63
    table("mz_chars",chars)
    font = []
    for index in range(64):
        char=chr(index+64 if index<32 else index)
        for row in GLYPHS.get(char,"00000")+"000":
            bits=int(row)
            pixels=[1 if bits & mask else 2 for mask in (4,2,1,0)]
            font.append(sum(v << (6-2*i) for i,v in enumerate(pixels)))
    table("tiny_font",font)
    path.write_text("\n".join(lines)+"\n")

