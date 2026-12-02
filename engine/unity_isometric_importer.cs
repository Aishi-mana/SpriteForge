using System;
using System.IO;
using UnityEditor;
using UnityEngine;

public static class SpriteForgeImporter {
    [Serializable] class Cell { public int index, asset, level; public float[] position; public bool blocked; }
    [Serializable] class Prop { public int asset, sw, sh, level; public float[] position, anchor_px; }
    [Serializable] class Face { public int index, asset; public float[] position; }
    [Serializable] class Stair { public int source, target; public string direction; }
    [Serializable] class Layout { public int[] tile_size; public int width, height, height_step; public Cell[] cells; public Face[] cliff_faces; public Prop[] props; public Stair[] stairs; }
    const float PPU=100f;
    static Vector3 Position(float[] p) => new Vector3(p[0]/PPU,-p[1]/PPU,0);
    static Sprite Load(string root,int id) {
        string path=root+"/sprites/"+id.ToString("D4")+".png";
        var importer=AssetImporter.GetAtPath(path) as TextureImporter;
        if(importer==null) throw new InvalidDataException("Missing texture: "+path);
        if(importer.textureType!=TextureImporterType.Sprite || importer.spriteImportMode!=SpriteImportMode.Single || importer.spritePixelsPerUnit!=PPU) {
            importer.textureType=TextureImporterType.Sprite; importer.spriteImportMode=SpriteImportMode.Single;
            importer.spritePixelsPerUnit=PPU; importer.mipmapEnabled=false; importer.textureCompression=TextureImporterCompression.Uncompressed;
            importer.SaveAndReimport();
        }
        var sprite=AssetDatabase.LoadAssetAtPath<Sprite>(path);
        if(sprite==null) throw new InvalidDataException("Missing sprite: "+path);
        return sprite;
    }
    static GameObject Node(string name,Transform parent,Vector3 position) {
        var go=new GameObject(name); go.transform.SetParent(parent,false); go.transform.localPosition=position; return go;
    }
    [MenuItem("Assets/SpriteForge/Import isometric map")]
    static void Import() {
        string path=AssetDatabase.GetAssetPath(Selection.activeObject);
        if(!path.EndsWith("/native-layout.json",StringComparison.Ordinal)) { EditorUtility.DisplayDialog("SpriteForge","Select native-layout.json inside Assets.","OK"); return; }
        string root=Path.GetDirectoryName(path).Replace('\\','/');
        var m=JsonUtility.FromJson<Layout>(File.ReadAllText(path));
        var scene=new GameObject("SpriteForgeMap");
        Undo.RegisterCreatedObjectUndo(scene,"Import SpriteForge map");
        try {
            var ground=Node("Ground",scene.transform,Vector3.zero);
            var props=Node("Props",scene.transform,Vector3.zero);
            var collision=Node("Collision",scene.transform,Vector3.zero);
            var stairs=Node("Stairs",scene.transform,Vector3.zero);
            foreach(var c in m.cells) {
                if(c.asset>=0) {
                    var go=Node("Tile"+c.index,ground.transform,Position(c.position));
                    var r=go.AddComponent<SpriteRenderer>(); r.sprite=Load(root,c.asset);
                    r.sortingOrder=2*(c.index%m.width+c.index/m.width)+1;
                }
                if(c.blocked) {
                    var go=Node("Blocked"+c.index+"_L"+c.level,collision.transform,Position(c.position));
                    float w=m.tile_size[0]/(2*PPU),h=m.tile_size[1]/(2*PPU);
                    go.AddComponent<PolygonCollider2D>().points=new[]{new Vector2(0,h),new Vector2(w,0),new Vector2(0,-h),new Vector2(-w,0)};
                }
            }
            if(m.cliff_faces!=null) foreach(var f in m.cliff_faces) {
                var go=Node("Cliff"+f.index,ground.transform,Position(f.position));
                var r=go.AddComponent<SpriteRenderer>(); r.sprite=Load(root,f.asset);
                r.sortingOrder=2*(f.index%m.width+f.index/m.width);
            }
            Array.Sort(m.props,(a,b)=>a.position[1].CompareTo(b.position[1]));
            int n=0;
            foreach(var p in m.props) {
                var anchor=Node("Prop"+n+"_L"+p.level,props.transform,Position(p.position));
                var go=Node("Artwork",anchor.transform,new Vector3((p.sw/2f-p.anchor_px[0])/PPU,(p.anchor_px[1]-p.sh/2f)/PPU,0));
                var r=go.AddComponent<SpriteRenderer>(); r.sprite=Load(root,p.asset);
                go.transform.localScale=new Vector3(p.sw/r.sprite.rect.width,p.sh/r.sprite.rect.height,1);
                r.sortingOrder=512+n++;
            }
            foreach(var s in m.stairs) Node("Stair_"+s.source+"_to_"+s.target+"_"+s.direction,stairs.transform,Position(m.cells[s.source].position));
            Selection.activeGameObject=scene;
        } catch { UnityEngine.Object.DestroyImmediate(scene); throw; }
    }
}
