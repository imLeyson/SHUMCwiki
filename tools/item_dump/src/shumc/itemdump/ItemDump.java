package shumc.itemdump;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.mojang.authlib.GameProfile;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.channel.embedded.EmbeddedChannel;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.World;
import org.bukkit.craftbukkit.CraftServer;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataContainer;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.Plugin;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.io.FileWriter;
import java.lang.reflect.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.function.Function;

/**
 * 百科「物品查询」用的物品导出（只在本地测试服跑，不上线）。
 *
 * 开服 5 秒后：放一个假玩家进服 → 用 CozyLife 管理员「道具总览」（ItemBrowser.categories()，含 CozyFish / CozyAbyss 的 shumcItemCatalog）
 * 拿到全部道具，再按 calls.txt 里列的工厂方法补上道具总览没收的（新道具、家常菜料、暖冬、香饵……）。
 * 每件真物品写出：材质、shumc: 模型、名字、说明（去颜色）、PDC 标记、能叠几个 → itemdump.dir/items-dump.json，然后关服。
 */
public final class ItemDump extends JavaPlugin {
    final List<Map<String, Object>> out = new ArrayList<>();
    final List<String> errors = new ArrayList<>();
    Player fp;
    ClassLoader lifeCl;
    Plugin life;

    @Override
    public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, () -> {
            try { run(); } catch (Throwable t) { t.printStackTrace(); errors.add("FATAL " + t); }
            write();
            Bukkit.shutdown();
        }, 100L);
    }

    void run() throws Exception {
        World w = Bukkit.getWorlds().get(0);
        fp = join("ItemDump", w);
        life = Bukkit.getPluginManager().getPlugin("CozyLife");
        lifeCl = life.getClass().getClassLoader();
        // 1. 道具总览
        Class<?> ib = lifeCl.loadClass("com.leyson.cozylife.ItemBrowser");
        Constructor<?> c = ib.getDeclaredConstructor(life.getClass());
        c.setAccessible(true);
        Object browser = c.newInstance(life);
        Method cats = ib.getDeclaredMethod("categories");
        cats.setAccessible(true);
        for (Object cat : (List<?>) cats.invoke(browser)) {
            String name = (String) rc(cat, "name");
            String source = (String) rc(cat, "source");
            @SuppressWarnings("unchecked") List<Function<Player, ItemStack>> items = (List<Function<Player, ItemStack>>) rc(cat, "items");
            int i = 0;
            for (Function<Player, ItemStack> f : items) {
                try { add(f.apply(fp), "browser", source + "|" + name, "#" + i); }
                catch (Throwable t) { errors.add("browser " + name + " #" + i + ": " + t); }
                i++;
            }
        }
        dumpRegistries();
        dumpMarket();
        // 2. calls.txt：插件 类 方法 [字符串参数来源]
        File calls = new File(System.getProperty("itemdump.calls", "calls.txt"));
        for (String line : java.nio.file.Files.readAllLines(calls.toPath(), StandardCharsets.UTF_8)) {
            line = line.trim();
            if (line.isEmpty() || line.startsWith("#")) continue;
            String[] f = line.split("\\s+");
            try { call(f); } catch (Throwable t) { errors.add(line + ": " + t); }
        }
    }

    /** f = [插件, 全类名, 方法名, 字符串参数…]；字符串参数写 @Map字段名 = 用那个静态 Map 的 key，写 a,b,c = 这几个值。 */
    void call(String[] f) throws Exception {
        Plugin pl = Bukkit.getPluginManager().getPlugin(f[0]);
        if (pl == null) { errors.add("no plugin " + f[0]); return; }
        Class<?> cls = pl.getClass().getClassLoader().loadClass(f[1]);
        String mname = f[2];
        List<String> strs = new ArrayList<>();
        if (f.length > 3) {
            if (f[3].startsWith("@")) {
                Field fd = cls.getDeclaredField(f[3].substring(1));
                fd.setAccessible(true);
                for (Object k : ((Map<?, ?>) fd.get(null)).keySet()) strs.add(String.valueOf(k));
            } else strs.addAll(Arrays.asList(f[3].split(",")));
        }
        int n = 0;
        for (Method m : cls.getDeclaredMethods()) {
            if (!m.getName().equals(mname) || !ItemStack.class.isAssignableFrom(m.getReturnType()) && !List.class.isAssignableFrom(m.getReturnType())) continue;
            m.setAccessible(true);
            List<Object> insts = new ArrayList<>();
            if (Modifier.isStatic(m.getModifiers())) insts.add(null);
            else if (cls.isEnum()) insts.addAll(Arrays.asList(cls.getEnumConstants()));
            else { Object o = find(pl, cls); if (o == null) { errors.add("no instance " + cls.getName()); return; } insts.add(o); }
            Class<?>[] pt = m.getParameterTypes();
            List<List<Object>> choices = new ArrayList<>();
            boolean ok = true;
            for (Class<?> t : pt) {
                List<Object> ch = new ArrayList<>();
                if (t == Material.class) ch.add(Material.WHITE_WOOL);
                else if (t.isEnum()) ch.addAll(Arrays.asList(t.getEnumConstants()));
                else if (t == int.class || t == Integer.class) ch.add(1);
                else if (t == long.class) ch.add(1L);
                else if (t == boolean.class) ch.add(false);
                else if (t == double.class) ch.add(1.0);
                else if (t == String.class) { if (strs.isEmpty()) ch.add(fp.getName()); else ch.addAll(strs); }
                else if (Player.class.isAssignableFrom(t)) ch.add(fp);
                else if (t == UUID.class) ch.add(fp.getUniqueId());
                else if (t == Material.class) ch.add(Material.WHITE_WOOL);
                else if (t.isRecord() || !t.isPrimitive()) {
                    // 声明类里装着这种记录的静态 List / Map
                    for (Field fd : cls.getDeclaredFields()) {
                        if (!Modifier.isStatic(fd.getModifiers())) continue;
                        fd.setAccessible(true);
                        Object v = fd.get(null);
                        Collection<?> col = v instanceof Collection<?> cc ? cc : v instanceof Map<?, ?> mm ? mm.values() : null;
                        if (col == null) continue;
                        for (Object o : col) if (t.isInstance(o)) ch.add(o);
                        if (!ch.isEmpty()) break;
                    }
                    if (ch.isEmpty() && t.isInstance(pl)) ch.add(pl);
                }
                if (ch.isEmpty()) { ok = false; break; }
                choices.add(ch);
            }
            if (!ok) { errors.add("skip " + cls.getSimpleName() + "#" + mname + Arrays.toString(pt)); continue; }
            // 只有一个参数有多个取值（够用）
            int multi = -1;
            for (int i = 0; i < choices.size(); i++) if (choices.get(i).size() > 1) { multi = i; break; }
            int count = multi < 0 ? 1 : choices.get(multi).size();
            for (Object inst : insts) for (int k = 0; k < count; k++) {
                Object[] args = new Object[pt.length];
                for (int i = 0; i < pt.length; i++) args[i] = i == multi ? choices.get(i).get(k) : choices.get(i).get(0);
                String argDesc = inst instanceof Enum<?> ie ? ie.name() : multi < 0 ? "" : String.valueOf(args[multi] instanceof Enum<?> e ? e.name() : args[multi] instanceof Record r ? recId(r) : args[multi]);
                try {
                    Object res = m.invoke(inst, args);
                    if (res instanceof ItemStack is) add(is, "call", cls.getSimpleName() + "#" + mname, argDesc);
                    else if (res instanceof List<?> l) for (Object o : l) if (o instanceof ItemStack is) { add(is, "call", cls.getSimpleName() + "#" + mname, argDesc); break; }
                    n++;
                } catch (Throwable t) { errors.add(cls.getSimpleName() + "#" + mname + "(" + argDesc + "): " + (t instanceof InvocationTargetException ite ? ite.getCause() : t)); }
            }
        }
        if (n == 0) errors.add("nothing from " + cls.getSimpleName() + "#" + mname);
    }

    static String recId(Record r) {
        try { return String.valueOf(rc(r, "id")); } catch (Exception e) { return r.toString(); }
    }

    static Object rc(Object o, String name) throws Exception {
        Method m = o.getClass().getDeclaredMethod(name);
        m.setAccessible(true);
        return m.invoke(o);
    }

    // ------------------------------------------------------------------ 茶屋行情：每个可出货物品的 ★1 / 👑 出货底价（平衡倍率后、行情前）

    final List<Map<String, Object>> market = new ArrayList<>();

    void dumpMarket() {
        try {
            Class<?> mmc = lifeCl.loadClass("com.leyson.cozylife.MarketManager");
            Object mm = find(life, mmc);
            if (mm == null) { errors.add("no MarketManager"); return; }
            Method cat = mmc.getDeclaredMethod("catalog"); cat.setAccessible(true);
            Method mult = mmc.getDeclaredMethod("mult", String.class); mult.setAccessible(true);
            for (Object e : (List<?>) cat.invoke(mm)) {
                Map<String, Object> r = new LinkedHashMap<>();
                String key = (String) rc(e, "key");
                r.put("key", key);
                r.put("cat", rc(e, "cat"));
                r.put("name", rc(e, "name"));
                r.put("model", rc(e, "model"));
                r.put("mat", String.valueOf(rc(e, "mat")));
                int ref1 = (Integer) rc(e, "ref1"), ref4 = (Integer) rc(e, "ref4");
                double m = (Double) mult.invoke(mm, key);
                r.put("ref1", ref1); r.put("ref4", ref4); r.put("mult", m);
                r.put("p1", Math.round(ref1 * m)); r.put("p4", Math.round(ref4 * m));
                market.add(r);
            }
        } catch (Throwable t) { errors.add("market: " + t); }
    }

    // ------------------------------------------------------------------ 注册表（枚举 / 静态表）原样导出

    final Map<String, Object> registries = new TreeMap<>();

    void dumpRegistries() {
        for (Plugin pl : Bukkit.getPluginManager().getPlugins()) {
            if (!pl.getName().startsWith("Cozy")) continue;
            try {
                File jar = new File(pl.getClass().getProtectionDomain().getCodeSource().getLocation().toURI());
                try (java.util.jar.JarFile jf = new java.util.jar.JarFile(jar)) {
                    for (java.util.jar.JarEntry je : Collections.list(jf.entries())) {
                        String n = je.getName();
                        if (!n.endsWith(".class") || !n.startsWith("com/leyson/") || n.contains("cozyui")) continue;
                        String cn = n.substring(0, n.length() - 6).replace('/', '.');
                        try { dumpClass(pl, Class.forName(cn, true, pl.getClass().getClassLoader())); }
                        catch (Throwable t) { }
                    }
                }
            } catch (Throwable t) { errors.add("registries " + pl.getName() + ": " + t); }
        }
        // 共享包（cozyui）只从 CozyLife 拿一份
        try {
            File jar = new File(life.getClass().getProtectionDomain().getCodeSource().getLocation().toURI());
            try (java.util.jar.JarFile jf = new java.util.jar.JarFile(jar)) {
                for (java.util.jar.JarEntry je : Collections.list(jf.entries())) {
                    String n = je.getName();
                    if (!n.endsWith(".class") || !n.startsWith("com/leyson/cozyui/")) continue;
                    try { dumpClass(life, Class.forName(n.substring(0, n.length() - 6).replace('/', '.'), true, lifeCl)); } catch (Throwable t) { }
                }
            }
        } catch (Throwable t) { errors.add("registries cozyui: " + t); }
    }

    void dumpClass(Plugin pl, Class<?> c) {
        String key = pl.getName() + ":" + c.getName().replaceFirst("^com\\.leyson\\.", "");
        if (c.isEnum()) {
            List<Object> rows = new ArrayList<>();
            for (Object e : c.getEnumConstants()) {
                Map<String, Object> r = new LinkedHashMap<>();
                r.put("_name", ((Enum<?>) e).name());
                for (Field f : c.getDeclaredFields()) {
                    if (Modifier.isStatic(f.getModifiers()) || f.isSynthetic()) continue;
                    try { f.setAccessible(true); r.put(f.getName(), val(f.get(e), 0)); } catch (Throwable t) { }
                }
                rows.add(r);
            }
            if (!rows.isEmpty() && rows.size() < 2000) registries.put(key, rows);
            return;
        }
        Map<String, Object> statics = new LinkedHashMap<>();
        for (Field f : c.getDeclaredFields()) {
            if (!Modifier.isStatic(f.getModifiers()) || f.isSynthetic()) continue;
            Class<?> t = f.getType();
            if (!(Collection.class.isAssignableFrom(t) || Map.class.isAssignableFrom(t) || t.isArray())) continue;
            try {
                f.setAccessible(true);
                Object v = f.get(null);
                int sz = v instanceof Collection<?> cc ? cc.size() : v instanceof Map<?, ?> mm ? mm.size() : v != null ? Array.getLength(v) : 0;
                if (sz == 0 || sz > 3000) continue;
                statics.put(f.getName(), val(v, 0));
            } catch (Throwable t2) { }
        }
        if (!statics.isEmpty()) registries.put(key, statics);
    }

    Object val(Object v, int depth) {
        if (v == null) return null;
        if (v instanceof String || v instanceof Number || v instanceof Boolean || v instanceof Character) return v;
        if (v instanceof Enum<?> e) return e.name();
        if (v instanceof org.bukkit.Keyed k) try { return k.getKey().toString(); } catch (Throwable t) { }
        if (v instanceof Component comp) return PLAIN.serialize(comp);
        if (v instanceof net.kyori.adventure.text.format.TextColor tc) return tc.asHexString();
        if (depth > 4) return String.valueOf(v);
        if (v instanceof Map<?, ?> m) { Map<String, Object> o = new LinkedHashMap<>(); for (Map.Entry<?, ?> e : m.entrySet()) o.put(String.valueOf(val(e.getKey(), depth + 1)), val(e.getValue(), depth + 1)); return o; }
        if (v instanceof Iterable<?> it) { List<Object> o = new ArrayList<>(); for (Object x : it) o.add(val(x, depth + 1)); return o; }
        if (v.getClass().isArray()) { List<Object> o = new ArrayList<>(); for (int i = 0; i < Array.getLength(v); i++) o.add(val(Array.get(v, i), depth + 1)); return o; }
        if (v instanceof Record r) {
            Map<String, Object> o = new LinkedHashMap<>();
            for (RecordComponent rc : r.getClass().getRecordComponents()) try { Method m = rc.getAccessor(); m.setAccessible(true); o.put(rc.getName(), val(m.invoke(r), depth + 1)); } catch (Throwable t) { }
            return o;
        }
        if (v.getClass().getName().startsWith("com.leyson")) {
            Map<String, Object> o = new LinkedHashMap<>();
            o.put("_class", v.getClass().getSimpleName());
            for (Field f : v.getClass().getDeclaredFields()) {
                if (Modifier.isStatic(f.getModifiers()) || f.isSynthetic()) continue;
                Class<?> t = f.getType();
                if (!(t.isPrimitive() || t == String.class || t.isEnum() || Collection.class.isAssignableFrom(t) || Map.class.isAssignableFrom(t) || t.isRecord())) continue;
                try { f.setAccessible(true); o.put(f.getName(), val(f.get(v), depth + 1)); } catch (Throwable t2) { }
            }
            return o;
        }
        return String.valueOf(v);
    }

    /** 在插件主类的字段里（再往下一层）找这个类的实例。 */
    Object find(Plugin pl, Class<?> cls) throws Exception {
        if (cls.isInstance(pl)) return pl;
        Deque<Object> q = new ArrayDeque<>();
        Set<Object> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        q.add(pl); seen.add(pl);
        int depth = 0;
        while (!q.isEmpty() && depth < 3) {
            int sz = q.size();
            for (int s = 0; s < sz; s++) {
                Object o = q.poll();
                for (Method gm : o.getClass().getDeclaredMethods()) {
                    if (gm.getParameterCount() == 0 && gm.getReturnType() == cls && !Modifier.isStatic(gm.getModifiers())) {
                        try { gm.setAccessible(true); Object v = gm.invoke(o); if (v != null) return v; } catch (Throwable t) { }
                    }
                }
                for (Class<?> k = o.getClass(); k != null && k != Object.class && k != JavaPlugin.class; k = k.getSuperclass()) {
                    for (Field fd : k.getDeclaredFields()) {
                        if (Modifier.isStatic(fd.getModifiers()) || fd.getType().isPrimitive()) continue;
                        if (!fd.getType().getName().startsWith("com.leyson") && !cls.isAssignableFrom(fd.getType())) continue;
                        try { fd.setAccessible(true); } catch (Exception e) { continue; }
                        Object v = fd.get(o);
                        if (v == null || seen.contains(v)) continue;
                        if (cls.isInstance(v)) return v;
                        seen.add(v);
                        q.add(v);
                    }
                }
            }
            depth++;
        }
        return null;
    }

    static final PlainTextComponentSerializer PLAIN = PlainTextComponentSerializer.plainText();

    void add(ItemStack it, String via, String group, String arg) {
        if (it == null || it.getType().isAir()) return;
        Map<String, Object> r = new LinkedHashMap<>();
        r.put("via", via);
        r.put("group", group);
        r.put("arg", arg);
        r.put("material", it.getType().getKey().toString());
        ItemMeta m = it.getItemMeta();
        if (m != null) {
            if (m.hasItemModel() && m.getItemModel() != null) r.put("model", m.getItemModel().toString());
            Component name = m.hasDisplayName() ? m.displayName() : m.hasItemName() ? m.itemName() : null;
            if (name != null) r.put("name", PLAIN.serialize(name));
            if (m.hasLore() && m.lore() != null) {
                List<String> lore = new ArrayList<>();
                for (Component c : m.lore()) lore.add(PLAIN.serialize(c));
                r.put("lore", lore);
            }
            if (m.hasCustomModelData()) try { r.put("cmd", m.getCustomModelData()); } catch (Exception ignored) { }
            Map<String, String> pdc = new TreeMap<>();
            PersistentDataContainer pc = m.getPersistentDataContainer();
            for (NamespacedKey k : pc.getKeys()) {
                String v = null;
                for (PersistentDataType<?, ?> t : List.of(PersistentDataType.STRING, PersistentDataType.INTEGER, PersistentDataType.LONG, PersistentDataType.BYTE, PersistentDataType.DOUBLE, PersistentDataType.FLOAT, PersistentDataType.SHORT)) {
                    try { if (pc.has(k, t)) { v = String.valueOf(pc.get(k, t)); break; } } catch (Exception ignored) { }
                }
                pdc.put(k.toString(), v == null ? "?" : v.length() > 120 ? v.substring(0, 120) : v);
            }
            if (!pdc.isEmpty()) r.put("pdc", pdc);
            if (m.hasMaxStackSize()) r.put("maxStack", m.getMaxStackSize());
            if (m.hasFood()) r.put("food", m.getFood().getNutrition() + "/" + m.getFood().getSaturation());
            if (m.hasEquippable()) r.put("equip", m.getEquippable().getSlot().name());
        }
        if (!r.containsKey("maxStack")) r.put("maxStack", it.getMaxStackSize());
        out.add(r);
    }

    void write() {
        try {
            File dir = new File(System.getProperty("itemdump.dir", "."));
            Gson g = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create();
            Map<String, Object> all = new LinkedHashMap<>();
            Map<String, String> ver = new LinkedHashMap<>();
            for (Plugin p : Bukkit.getPluginManager().getPlugins()) if (p.getName().startsWith("Cozy")) ver.put(p.getName(), p.getPluginMeta().getVersion());
            all.put("versions", ver);
            all.put("market", market);
            all.put("items", out);
            try (FileWriter fw = new FileWriter(new File(dir, "registries-dump.json"), StandardCharsets.UTF_8)) { g.toJson(registries, fw); }
            all.put("errors", errors);
            try (FileWriter fw = new FileWriter(new File(dir, "items-dump.json"), StandardCharsets.UTF_8)) { g.toJson(all, fw); }
            getLogger().info("ITEMDUMP DONE " + out.size() + " items, " + errors.size() + " errors");
        } catch (Exception e) { e.printStackTrace(); }
    }

    int port = 40000;

    Player join(String name, World w) {
        UUID uuid = UUID.nameUUIDFromBytes(("fp:" + name).getBytes(StandardCharsets.UTF_8));
        MinecraftServer server = ((CraftServer) Bukkit.getServer()).getServer();
        ServerLevel level = ((CraftWorld) w).getHandle();
        GameProfile gp = new GameProfile(uuid, name);
        ServerPlayer sp = new ServerPlayer(server, level, gp, ClientInformation.createDefault());
        Connection conn = new Connection(PacketFlow.SERVERBOUND);
        EmbeddedChannel ch = new EmbeddedChannel(new ChannelInboundHandlerAdapter());
        conn.channel = ch;
        ch.pipeline().addLast("packet_handler", conn);
        conn.address = new InetSocketAddress("127.0.0.1", port++);
        server.getPlayerList().placeNewPlayer(conn, sp, CommonListenerCookie.createInitial(gp, false));
        Player p = sp.getBukkitEntity();
        p.teleport(w.getSpawnLocation());
        return p;
    }
}
