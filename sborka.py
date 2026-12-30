"""Собирает своё расширение Handy: build/extension (для проверки) и build/handy-<версия>.vsix.

python sborka.py            пакет для всех
python sborka.py lichnaya   пакет для себя, с полосками лимита (lichnoe/limits.js). Никому не отдавать.
Node и vsce не нужны: .vsix это zip с двумя описаниями. В VS Code ничего не ставит.
"""
import glob
import json
import os
import re
import shutil
import sys
import zipfile
from xml.sax.saxutils import escape, quoteattr

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "extension")
BUILD = os.path.join(HERE, "build")
OUT = os.path.join(BUILD, "extension")
MINE = sys.argv[1:] == ["lichnaya"]

MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
<Metadata>
<Identity Language="en-US" Id={name} Version={version} Publisher={publisher}/>
<DisplayName>{title}</DisplayName>
<Description xml:space="preserve">{description}</Description>
<Tags>{tags}</Tags>
<Categories>{categories}</Categories>
<GalleryFlags>Public</GalleryFlags>
<Properties>
<Property Id="Microsoft.VisualStudio.Code.Engine" Value={engine}/>
<Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value={kind}/>
<Property Id="Microsoft.VisualStudio.Services.Links.Source" Value={repo}/>
<Property Id="Microsoft.VisualStudio.Services.Links.GitHub" Value={repo}/>
<Property Id="Microsoft.VisualStudio.Services.Links.Support" Value={bugs}/>
<Property Id="Microsoft.VisualStudio.Services.Links.Learn" Value={home}/>
<Property Id="Microsoft.VisualStudio.Services.Branding.Color" Value={color}/>
<Property Id="Microsoft.VisualStudio.Services.Branding.Theme" Value={theme}/>
<Property Id="Microsoft.VisualStudio.Services.GitHubFlavoredMarkdown" Value="true"/>
<Property Id="Microsoft.VisualStudio.Services.Content.Pricing" Value="Free"/>
</Properties>
<License>extension/LICENSE.txt</License>
<Icon>extension/media/icon.png</Icon>
</Metadata>
<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
<Dependencies/>
<Assets>
<Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
<Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true"/>
<Asset Type="Microsoft.VisualStudio.Services.Content.License" Path="extension/LICENSE.txt" Addressable="true"/>
<Asset Type="Microsoft.VisualStudio.Services.Icons.Default" Path="extension/media/icon.png" Addressable="true"/>
</Assets>
</PackageManifest>
"""
TYPES = {"json": "application/json", "vsixmanifest": "text/xml", "js": "application/javascript", "css": "text/css",
         "svg": "image/svg+xml", "png": "image/png", "webp": "image/webp", "md": "text/markdown", "txt": "text/plain",
         "cmd": "text/plain", "sh": "text/plain"}


def sprites():
    """Кадры берутся по списку SPRITES из page.js"""
    out = os.path.join(OUT, "media", "sprites")
    os.makedirs(out)
    with open(os.path.join(SRC, "src", "page.js"), encoding="utf-8") as f:
        line = re.search(r"const SPRITES = \{(.*?)\};", f.read()).group(1)
    for name, n in re.findall(r"(\w+): (\d+)", line):
        files = glob.glob(os.path.join(HERE, "assets", "handy", f"{name}_[0-9]*.png"))
        if len(files) != int(n):
            raise SystemExit(f"{name}: в page.js кадров {n}, в assets/handy {len(files)}")
        for f in files:
            Image.open(f).save(os.path.join(out, os.path.basename(f)[:-4] + ".webp"), quality=92, method=4)


def icon():
    im = Image.open(os.path.join(HERE, "assets", "handy", "walk_0.png")).convert("RGBA")
    im = im.crop(im.getbbox())
    side = int(max(im.size) * 1.08)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    sq.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, "media", "icon.png"))


def pack():
    with open(os.path.join(OUT, "package.json"), encoding="utf-8") as f:
        p = json.load(f)
    manifest = MANIFEST.format(name=quoteattr(p["name"]), version=quoteattr(p["version"]), publisher=quoteattr(p["publisher"]),
                               title=escape(p["displayName"]), description=escape(p["description"]),
                               tags=escape(",".join(p["keywords"])), categories=escape(",".join(p["categories"])),
                               engine=quoteattr(p["engines"]["vscode"]), kind=quoteattr(",".join(p["extensionKind"])), repo=quoteattr(p["repository"]["url"]),
                               bugs=quoteattr(p["bugs"]["url"]), home=quoteattr(p["homepage"]),
                               color=quoteattr(p["galleryBanner"]["color"]), theme=quoteattr(p["galleryBanner"]["theme"]))
    types = "".join(f'<Default Extension=".{k}" ContentType="{v}"/>' for k, v in TYPES.items())
    types = f'<?xml version="1.0" encoding="utf-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">{types}</Types>'
    vsix = os.path.join(BUILD, f"{p['name']}-{p['version']}{'-lichnaya' if MINE else ''}.vsix")
    with zipfile.ZipFile(vsix, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("extension.vsixmanifest", manifest)
        z.writestr("[Content_Types].xml", types)
        for folder, _, files in sorted(os.walk(OUT)):
            for f in sorted(files):
                full = os.path.join(folder, f)
                if f.rsplit(".", 1)[-1] not in TYPES:
                    raise SystemExit(f"Неизвестный тип файла: {full}")
                z.write(full, "extension/" + os.path.relpath(full, OUT).replace(os.sep, "/"))
    print(vsix, f"{os.path.getsize(vsix) / 1e6:.1f} MB")


if __name__ == "__main__":
    if sys.argv[1:] and not MINE:
        raise SystemExit(__doc__)
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    if MINE:
        shutil.copyfile(os.path.join(HERE, "lichnoe", "limits.js"), os.path.join(OUT, "src", "limits.js"))
        with open(os.path.join(OUT, "package.json"), encoding="utf-8") as f:
            own = json.load(f)
        own["publisher"] = "handy-dev"                                   # другой издатель: Marketplace не заменит личную сборку общей
        with open(os.path.join(OUT, "package.json"), "w", encoding="utf-8") as f:
            json.dump(own, f, indent=2, ensure_ascii=False)
    for folder, _, files in os.walk(OUT):                                # токен не должен попасть в пакет для всех
        for f in files:
            if not MINE and f.endswith((".js", ".json")):
                with open(os.path.join(folder, f), encoding="utf-8") as h:
                    if re.search(r"credentials|oauth|anthropic[.]com", h.read()):
                        raise SystemExit(f"Личный код в публичной сборке: {f}")
    sprites()
    icon()
    pack()
