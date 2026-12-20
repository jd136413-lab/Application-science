// Widgets de l'écran d'accueil NovaSTEM (planche 123, 19/12/2026 ; nouveau style le 20/12/2026).
//
// Ce fichier est copié dans le projet Android par .github/workflows/app.yml (le dossier android/ n'est pas
// gardé dans le dépôt : il est recréé à chaque compilation). Les données et les réglages viennent de l'appli
// (lib/fidelite/widgets_accueil.dart) : un seul texte JSON, clé « nw_donnees », gardé par le plugin home_widget.
// Ici, on ne fait que DESSINER (RemoteViews, le seul moyen de dessiner un widget Android) :
//  - 2 widgets : À la une (WidgetUne), Le jeu du jour (WidgetJeu) (« Les 3 du jour » retiré le 20/12) ;
//  - 3 mises en page chacun, choisies selon la taille réelle du widget (petit 2×2, moyen 4×2, grand 4×4) ;
//  - réglages appliqués : thème (auto / clair / sombre / couleur), opacité du fond, coins, taille du texte,
//    éléments affichés, ce qu'ouvre un toucher ;
//  - style (20/12) : grande image de la fiche en fond avec un voile sombre pour lire le texte, sinon dégradé de la
//    couleur du domaine et sa grande icône en filigrane (comme la carte « À la une » de l'accueil) ; tuiles des jeux
//    colorées, série, prochain élément du tableau périodique et sa barre d'atomes. Les fonds dégradés, les photos et
//    les barres sont dessinés ici en images (Bitmap) : les RemoteViews ne savent pas dessiner de dégradé variable.
//    Toutes les couleurs viennent de l'appli (StyleWidget dans widgets_accueil.dart), l'aperçu des réglages aussi.
// Sans l'appli, Android redessine les widgets toutes les 3 heures (updatePeriodMillis) : si le jour a changé,
// les widgets le montrent (jeux « à jouer ») sans rien télécharger.
package fr.novum.novum

import android.appwidget.AppWidgetManager
import android.content.Context
import android.content.SharedPreferences
import android.content.res.Configuration
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.BitmapShader
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Path
import android.graphics.PorterDuff
import android.graphics.PorterDuffColorFilter
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.text.SpannableString
import android.text.Spanned
import android.text.style.ForegroundColorSpan
import android.util.TypedValue
import android.view.View
import android.widget.RemoteViews
import es.antonborri.home_widget.HomeWidgetLaunchIntent
import es.antonborri.home_widget.HomeWidgetProvider
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale

/** « À la une » : la découverte la plus importante du moment. */
class WidgetUne : WidgetNovaSTEM("une")

/** « Le jeu du jour » : Juste Chiffre et quiz « Ce jour-là », et la série. */
class WidgetJeu : WidgetNovaSTEM("jeu")

/** Partie commune aux widgets. */
abstract class WidgetNovaSTEM(private val type: String) : HomeWidgetProvider() {

    override fun onUpdate(context: Context, appWidgetManager: AppWidgetManager, appWidgetIds: IntArray, widgetData: SharedPreferences) {
        for (id in appWidgetIds) dessiner(context, appWidgetManager, id, widgetData)
    }

    // Widget agrandi ou réduit sur le bureau : nouvelle mise en page adaptée.
    override fun onAppWidgetOptionsChanged(context: Context, appWidgetManager: AppWidgetManager, appWidgetId: Int, newOptions: Bundle) {
        super.onAppWidgetOptionsChanged(context, appWidgetManager, appWidgetId, newOptions)
        dessiner(context, appWidgetManager, appWidgetId, context.getSharedPreferences("HomeWidgetPreferences", Context.MODE_PRIVATE))
    }

    private fun dessiner(context: Context, gestionnaire: AppWidgetManager, id: Int, prefs: SharedPreferences) {
        val vues = try {
            DessinWidgets(context, type, gestionnaire.getAppWidgetOptions(id), prefs.getString("nw_donnees", null)).dessiner()
        } catch (e: Exception) {
            // Jamais de widget « Problème de chargement » : au pire, le message d'attente.
            DessinWidgets(context, type, Bundle(), null).dessiner()
        }
        gestionnaire.updateAppWidget(id, vues)
    }
}

/** Couleurs d'un widget dans un mode (clair, sombre, couleur), envoyées par l'appli (StyleWidget). */
private class Style(private val j: JSONObject?, private val mode: String) {
    private fun c(cle: String, clair: Long, sombre: Long, couleur: Long): Int =
        (j?.optLong(cle, Long.MIN_VALUE)?.takeIf { it != Long.MIN_VALUE } ?: when (mode) { "sombre" -> sombre; "couleur" -> couleur; else -> clair }).toInt()
    val degrade: IntArray = j?.optJSONArray("degrade")?.let { a -> IntArray(a.length()) { a.optLong(it).toInt() } }
        ?: when (mode) { "sombre" -> intArrayOf(0xFF2E2A52.toInt(), 0xFF1F1E2E.toInt(), 0xFF16161D.toInt()); "couleur" -> intArrayOf(0xFF8C82F5.toInt(), 0xFF5B4CF0.toInt(), 0xFF2A1C9E.toInt()); else -> intArrayOf(0xFFDEDBFC.toInt(), 0xFFF3F2FE.toInt(), -1) }
    val filigrane = c("filigrane", 0x1C5B4CF0, 0x33B3AAFF, 0x24FFFFFF)
    val texte = c("texte", 0xFF17161F, 0xFFF2F1F6, 0xFFFFFFFF)
    val discret = c("discret", 0xFF5E5C6B, 0xFFA9A8B6, 0xCCFFFFFF)
    val surface = c("surface", 0xFFFFFFFF, 0xFF1A1A22, 0xFF3A2FA8)
    val etoileVide = c("etoile_vide", 0xFFDDDBE5, 0x40FFFFFF, 0x66FFFFFF)
    val pastille = c("pastille", 0xFF5B4CF0, 0xFF5B4CF0, 0x38FFFFFF)
    val surPastille = c("sur_pastille", 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF)
    val voile = c("voile", 0xFF000000, 0xFF000000, 0xFF1A1450)
    val piste = c("piste", 0x1417161F, 0x1FFFFFFF, 0x38FFFFFF)
    val serie = c("serie", 0xFFE8650A, 0xFFFF8A3D, 0xFFFFC27A)
    val aJouer = c("a_jouer", 0xFFFF5A8A, 0xFFFF5A8A, 0xFFFFFFFF)
    val surAJouer = c("sur_a_jouer", 0xFFFFFFFF, 0xFFFFFFFF, 0xFF5B4CF0)
    fun jeu(cle: String, defaut: Long) = c(cle, defaut, defaut, defaut)
}

/** Dessine un widget (une RemoteViews) à partir des données JSON de l'appli. */
private class DessinWidgets(private val ctx: Context, private val type: String, options: Bundle, json: String?) {
    private val d: JSONObject? = try { if (json.isNullOrEmpty()) null else JSONObject(json) } catch (e: Exception) { null }
    private val r: JSONObject = d?.optJSONObject("reglages")?.optJSONObject(type) ?: JSONObject()
    private val t: JSONObject = d?.optJSONObject("textes") ?: JSONObject()
    private val densite = ctx.resources.displayMetrics.density

    // Taille réelle du widget sur le bureau (en dp), en mode portrait.
    private val largeur = options.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, 0).takeIf { it > 0 } ?: 150
    private val hauteur = options.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 0).takeIf { it > 0 } ?: 150
    private val taille = when {
        largeur < 200 -> "petit"
        hauteur < 200 -> "moyen"
        else -> "grand"
    }

    // Réglages
    private val echelle = r.optInt("texte", 100) / 100f
    private val coins = r.optInt("coins", 16)
    private val opacite = r.optInt("opacite", 100).coerceIn(0, 100)
    private val ouvrirAccueil = r.optString("ouvrir", "fiche") == "accueil"
    private fun montre(cle: String, defaut: Boolean = true) = r.optBoolean(cle, defaut)

    /** Arrondi des coins en dp. « Arrondis » (16) suit, sur Android 12 et plus, l'arrondi des autres widgets. */
    private val rayon: Float = if (coins == 16 && Build.VERSION.SDK_INT >= 31) rayonSysteme() ?: 16f else coins.toFloat()

    private fun rayonSysteme(): Float? {
        val id = ctx.resources.getIdentifier("system_app_widget_background_radius", "dimen", "android")
        return if (id != 0) ctx.resources.getDimension(id) / densite else null
    }

    /** Mode de couleurs : « couleur », ou clair / sombre (« auto » : comme le téléphone). */
    private val mode: String = when (r.optString("theme", "auto")) {
        "couleur" -> "couleur"
        "clair" -> "clair"
        "sombre" -> "sombre"
        else -> if ((ctx.resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES) "sombre" else "clair"
    }

    // Jour des données (l'appli les a-t-elle envoyées aujourd'hui ?)
    private val aujourdhui = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date())
    private val hier = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Calendar.getInstance().apply { add(Calendar.DAY_OF_YEAR, -1) }.time)
    private val jourDonnees = d?.optString("jour", "") ?: ""
    private val duJour = jourDonnees == aujourdhui

    private fun texte(cle: String, defaut: String = "") = t.optString(cle, defaut)

    private fun style(o: JSONObject?) = Style(o?.optJSONObject("style")?.optJSONObject(mode), mode)

    fun dessiner(): RemoteViews = when (type) {
        "jeu" -> dessinerJeu()
        else -> dessinerUne()
    }

    // ------------------------------------------------------------------ outils

    // Mise en page selon le widget et la taille (noms écrits en entier : le « nettoyeur » R8 garde ainsi les fichiers).
    private fun mise(nom: String): Int = when (type) {
        "jeu" -> when (nom) { "petit" -> R.layout.nw_jeu_petit; "moyen" -> R.layout.nw_jeu_moyen; else -> R.layout.nw_jeu_grand }
        else -> when (nom) { "petit" -> R.layout.nw_une_petit; "moyen" -> R.layout.nw_une_moyen; else -> R.layout.nw_une_grand }
    }

    private fun RemoteViews.texte(id: Int, valeur: CharSequence?, tailleSp: Float, couleur: Int) {
        setTextViewText(id, valeur ?: "")
        setTextViewTextSize(id, TypedValue.COMPLEX_UNIT_SP, tailleSp * echelle)
        setTextColor(id, couleur)
    }

    private fun RemoteViews.visible(id: Int, oui: Boolean) = setViewVisibility(id, if (oui) View.VISIBLE else View.GONE)

    /** Teinte une forme blanche (ou une icône) : couleur et transparence de [couleur]. */
    private fun RemoteViews.teinte(id: Int, couleur: Int) {
        setInt(id, "setColorFilter", couleur or 0xFF000000.toInt())
        setInt(id, "setImageAlpha", Color.alpha(couleur))
    }

    /** Fond uni : forme aux coins choisis, couleur et opacité (message d'attente, bas du grand « À la une »). */
    private fun RemoteViews.fond(couleur: Int) {
        val forme = when (coins) { 0 -> R.drawable.nw_fond_0; 8 -> R.drawable.nw_fond_8; 24 -> R.drawable.nw_fond_24; else -> R.drawable.nw_fond_systeme }
        setImageViewResource(R.id.fond, forme)
        setInt(R.id.fond, "setColorFilter", couleur or 0xFF000000.toInt())
        setInt(R.id.fond, "setImageAlpha", (opacite * Color.alpha(couleur)) / 100)
    }

    /** Forme des tuiles intérieures : arrondi un peu plus petit que celui du widget. */
    private fun tuile(): Int = when {
        rayon <= 8f -> R.drawable.nw_tuile_6
        rayon < 20f -> R.drawable.nw_tuile_10
        else -> R.drawable.nw_tuile_14
    }

    private fun lien(chemin: String) = HomeWidgetLaunchIntent.getActivity(ctx, MainActivity::class.java, Uri.parse("novastem://widget/$chemin"))

    /** En-tête : logo, nom du widget, puis à droite la série (pastille flamme + nombre) ou une petite info. */
    private fun RemoteViews.entete(titre: String, couleurTitre: Int, info: String?, serie: Int, st: Style?) {
        texte(R.id.entete_titre, titre, 10.5f, couleurTitre)
        val avecSerie = serie > 0 && st != null
        visible(R.id.serie, avecSerie)
        if (avecSerie && st != null) {
            teinte(R.id.serie_fond, avecAlpha(st.serie, if (mode == "couleur") 0.24f else 0.16f))
            setInt(R.id.serie_flamme, "setColorFilter", st.serie)
            texte(R.id.serie_nombre, serie.toString(), 12f, st.serie)
        }
        visible(R.id.entete_info, !info.isNullOrEmpty() && !avecSerie)
        if (!info.isNullOrEmpty()) texte(R.id.entete_info, info, 10.5f, couleurTitre)
    }

    /** Pastille : forme teintée, texte par-dessus. [fond] null : texte seul, sans forme. */
    private fun RemoteViews.pastille(id: Int, idFond: Int, idTexte: Int, valeur: String, tailleSp: Float, fond: Int?, couleur: Int) {
        visible(id, valeur.isNotEmpty())
        visible(idFond, fond != null)
        if (fond != null) teinte(idFond, fond)
        texte(idTexte, valeur, tailleSp, couleur)
    }

    /** « ★★★★☆ » : étoiles pleines dorées, les autres discrètes. */
    private fun etoiles(note: Int, vide: Int): CharSequence {
        val n = note.coerceIn(0, 5)
        val s = SpannableString("★".repeat(5))
        s.setSpan(ForegroundColorSpan(0xFFE0A800.toInt()), 0, n, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        if (n < 5) s.setSpan(ForegroundColorSpan(vide), n, 5, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        return s
    }

    /** Série affichée : celle d'aujourd'hui, ou d'hier si l'appli n'a pas encore été ouverte aujourd'hui. */
    private fun serie(): Int {
        val s = d?.optInt("serie", 0) ?: 0
        return if (duJour || jourDonnees == hier) s else 0
    }

    /** Date de mise à jour : « 14:32 » aujourd'hui, sinon la date (« 18 déc. »). */
    private fun maj(): String = if (duJour) d?.optString("heure", "") ?: "" else d?.optString("date", "") ?: ""

    /** Vue « en attente » (appli jamais ouverte, ou rien à montrer). */
    private fun attente(message: String): RemoteViews {
        val v = RemoteViews(ctx.packageName, mise("petit"))
        val st = Style(null, mode)
        v.fond(st.surface)
        v.visible(R.id.contenu, false)
        v.visible(R.id.vide, true)
        v.texte(R.id.vide, message, 13f, st.discret)
        v.setOnClickPendingIntent(R.id.racine, lien("accueil"))
        return v
    }

    // ------------------------------------------------------------- dessins (Bitmap)

    /** Toile de [lDp] × [hDp] dp, à la densité de l'écran mais jamais plus de [max] pixels de côté
     *  (les images d'un widget passent d'une appli à l'autre : elles doivent rester légères). */
    private fun toile(lDp: Float, hDp: Float, max: Int = 560): Triple<Bitmap, Canvas, Float> {
        var k = densite
        if (maxOf(lDp, hDp) * k > max) k = max / maxOf(lDp, hDp)
        val b = Bitmap.createBitmap((lDp * k).toInt().coerceAtLeast(8), (hDp * k).toInt().coerceAtLeast(8), Bitmap.Config.ARGB_8888)
        return Triple(b, Canvas(b), k)
    }

    /** Contour arrondi ([basArrondi] false : coins du bas carrés, pour le haut du grand « À la une »). */
    private fun contour(l: Float, h: Float, rPx: Float, basArrondi: Boolean = true): Path {
        val b = if (basArrondi) rPx else 0f
        return Path().apply { addRoundRect(RectF(0f, 0f, l, h), floatArrayOf(rPx, rPx, rPx, rPx, b, b, b, b), Path.Direction.CW) }
    }

    /** Image (photo d'une fiche ou icône) lue depuis un fichier, réduite pour ne pas dépasser [cote] pixels environ. */
    private fun lire(chemin: String, cote: Int): Bitmap? {
        if (chemin.isEmpty() || !File(chemin).exists()) return null
        val bornes = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(chemin, bornes)
        if (bornes.outWidth <= 0 || bornes.outHeight <= 0) return null
        var echantillon = 1
        while (minOf(bornes.outWidth, bornes.outHeight) / (echantillon * 2) >= cote) echantillon *= 2
        return BitmapFactory.decodeFile(chemin, BitmapFactory.Options().apply { inSampleSize = echantillon })
    }

    /**
     * Fond « décoré » d'un widget, de [lDp] × [hDp] dp :
     *  - avec une photo : la photo recadrée, un léger voile en haut (en-tête) et un voile plus fort en bas (titre) ;
     *  - sans photo : le dégradé du style (parti du coin en haut à droite), à l'opacité choisie, et la grande icône
     *    [symbole] en filigrane dans le coin (comme la carte « À la une » de l'accueil).
     * Mêmes proportions que l'aperçu de l'appli (ecran_widgets.dart, _Decor).
     */
    private fun decor(lDp: Float, hDp: Float, st: Style, symbole: String, photo: Bitmap?, basArrondi: Boolean = true): Bitmap {
        val (b, c, k) = toile(lDp, hDp)
        val l = b.width.toFloat()
        val h = b.height.toFloat()
        c.clipPath(contour(l, h, rayon * k, basArrondi))
        val p = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
        if (photo != null) {
            // Recadrage « centre » : la photo remplit tout le cadre sans être déformée.
            val e = maxOf(l / photo.width, h / photo.height)
            val m = Matrix().apply { setScale(e, e); postTranslate((l - photo.width * e) / 2f, (h - photo.height * e) / 2f) }
            c.drawBitmap(photo, m, p)
            p.shader = LinearGradient(0f, 0f, 0f, h * 0.34f, avecAlpha(st.voile, 0.42f), avecAlpha(st.voile, 0f), Shader.TileMode.CLAMP)
            c.drawRect(0f, 0f, l, h * 0.34f, p)
            p.shader = LinearGradient(0f, h * 0.28f, 0f, h, intArrayOf(avecAlpha(st.voile, 0f), avecAlpha(st.voile, 0.5f), avecAlpha(st.voile, 0.88f)),
                floatArrayOf(0f, 0.5f, 1f), Shader.TileMode.CLAMP)
            c.drawRect(0f, h * 0.28f, l, h, p)
            return b
        }
        val cols = if (st.degrade.size >= 3) st.degrade else intArrayOf(st.surface, st.surface, st.surface)
        p.shader = RadialGradient(l * 0.85f, h * 0.15f, 1.3f * minOf(l, h), cols, floatArrayOf(0f, 0.45f, 1f), Shader.TileMode.CLAMP)
        p.alpha = (opacite * 255) / 100
        c.drawRect(0f, 0f, l, h, p)
        val icone = lire(symbole, 192)
        if (icone != null) {
            val s = minOf(minOf(lDp, hDp) * 0.92f, 190f) * k
            val q = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG).apply {
                colorFilter = PorterDuffColorFilter(st.filigrane or 0xFF000000.toInt(), PorterDuff.Mode.SRC_IN)
                alpha = Color.alpha(st.filigrane) * maxOf(opacite, 40) / 100
            }
            c.drawBitmap(icone, null, RectF(l - s * 0.7f, -s * 0.18f, l + s * 0.3f, s * 0.82f), q)
        }
        return b
    }

    /** Barre de progression arrondie (atomes vers le prochain élément). */
    private fun barre(lDp: Float, hDp: Float, part: Float, piste: Int, plein: Int): Bitmap {
        val (b, c, _) = toile(lDp, hDp, 700)
        val l = b.width.toFloat()
        val h = b.height.toFloat()
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.color = piste
        c.drawRoundRect(RectF(0f, 0f, l, h), h / 2, h / 2, p)
        val x = part.coerceIn(0f, 1f)
        if (x > 0f) {
            p.color = plein
            c.drawRoundRect(RectF(0f, 0f, maxOf(h, l * x), h), h / 2, h / 2, p)
        }
        return b
    }

    // ---------------------------------------------------------------- À la une

    private fun dessinerUne(): RemoteViews {
        if (d == null) return attente(texte("vide", ctx.getString(R.string.nw_vide)))
        val fiches = d.optJSONArray("une") ?: JSONArray()
        if (fiches.length() == 0) return attente(texte("aucune", ctx.getString(R.string.nw_vide)))
        val f = fiches.getJSONObject(0)
        val st = style(f)
        val v = RemoteViews(ctx.packageName, mise(taille))
        v.visible(R.id.vide, false)
        val id = f.optString("id")
        v.setOnClickPendingIntent(R.id.racine, if (ouvrirAccueil) lien("accueil") else lien("fiche/$id"))
        v.setContentDescription(R.id.racine, f.optString("titre"))
        val autres = if (taille == "grand") minOf(fiches.length() - 1, 2) else 0
        // Partie « image » : tout le widget, ou le haut du grand format (le bas a une hauteur fixe : 40 + 50 par fiche).
        val bas = if (autres > 0) 40f + 50f * autres else 0f
        val hImage = hauteur - bas
        val photo = if (montre("image")) lire(f.optString("image", ""), 640) else null
        val dessin = decor(largeur.toFloat(), hImage, st, f.optString("symbole", ""), photo, basArrondi = autres == 0)
        photo?.recycle()
        if (taille == "grand") {
            v.fond(st.surface)
            v.setImageViewBitmap(R.id.haut_image, dessin)
            v.visible(R.id.haut_image, true)
        } else {
            v.visible(R.id.fond, false)
            v.setImageViewBitmap(R.id.decor, dessin)
            v.visible(R.id.decor, true)
        }
        // Couleurs du texte : blanc sur la photo, sinon celles du style.
        val surPhoto = photo != null
        val cTexte = if (surPhoto) Color.WHITE else st.texte
        val cDiscret = if (surPhoto) 0xE0FFFFFF.toInt() else st.discret
        val cVide = if (surPhoto) 0x66FFFFFF else st.etoileVide
        val g = taille == "grand"
        v.entete(texte("une", ctx.getString(R.string.nw_nom_une)), cDiscret, maj(), 0, null)
        v.pastille(R.id.famille, R.id.famille_fond, R.id.famille_texte, f.optString("famille"), if (taille == "petit") 10.5f else 11f,
            if (surPhoto) 0x38FFFFFF else st.pastille, if (surPhoto) Color.WHITE else st.surPastille)
        v.texte(R.id.titre, f.optString("titre"), when (taille) { "petit" -> 14f; "moyen" -> 16f; else -> 18f }, cTexte)
        v.visible(R.id.etoiles, montre("etoiles"))
        v.texte(R.id.etoiles, etoiles(f.optInt("importance"), cVide), when (taille) { "petit" -> 11f; "moyen" -> 12f; else -> 13f }, cTexte)
        if (taille != "petit") {
            val source = if (montre("source")) f.optString("source") else ""
            v.visible(R.id.source, source.isNotEmpty())
            v.texte(R.id.source, if (montre("etoiles")) "  ·  $source" else source, if (g) 12.5f else 11.5f, cDiscret)
        }
        if (g) {
            // « Aussi à la une » : deux autres fiches importantes, chacune ouvre sa fiche.
            v.visible(R.id.aussi, autres > 0)
            v.texte(R.id.aussi_titre, texte("aussi"), 10.5f, st.discret)
            val lignes = listOf(intArrayOf(R.id.aussi1, R.id.aussi1_fond, R.id.aussi1_symbole, R.id.aussi1_titre),
                intArrayOf(R.id.aussi2, R.id.aussi2_fond, R.id.aussi2_symbole, R.id.aussi2_titre))
            for ((i, ids) in lignes.withIndex()) {
                val autre = if (i < autres) fiches.getJSONObject(i + 1) else null
                v.visible(ids[0], autre != null)
                if (autre == null) continue
                v.teinte(ids[1], if (mode == "couleur") 0x33FFFFFF else autre.optLong("couleur", 0xFF5B4CF0).toInt())
                val icone = lire(autre.optString("symbole", ""), 96)
                v.visible(ids[2], icone != null)
                if (icone != null) v.setImageViewBitmap(ids[2], icone)
                v.texte(ids[3], autre.optString("titre"), 13f, st.texte)
                v.setOnClickPendingIntent(ids[0], if (ouvrirAccueil) lien("accueil") else lien("fiche/${autre.optString("id")}"))
            }
        }
        return v
    }

    // ---------------------------------------------------------- Le jeu du jour

    private fun dessinerJeu(): RemoteViews {
        if (d == null) return attente(texte("vide", ctx.getString(R.string.nw_vide)))
        val j = d.optJSONObject("jeu") ?: JSONObject()
        val st = style(j)
        val v = RemoteViews(ctx.packageName, mise(taille))
        v.visible(R.id.vide, false)
        v.visible(R.id.fond, false)
        v.setImageViewBitmap(R.id.decor, decor(largeur.toFloat(), hauteur.toFloat(), st, j.optString("symbole", ""), null))
        v.visible(R.id.decor, true)
        val quels = r.optString("jeux", "les_deux")
        val chiffreFait = duJour && j.optBoolean("chiffre_fait")
        val quizFait = duJour && j.optBoolean("quiz_fait")
        val s = serie()
        val g = taille == "grand"
        val nom = if (taille == "petit") texte("jeux", ctx.getString(R.string.nw_nom_jeu)) else texte("jeu", ctx.getString(R.string.nw_nom_jeu))
        v.entete(nom, st.discret, null, if (g || !montre("serie")) 0 else s, st)
        v.setOnClickPendingIntent(R.id.racine, lien(if (ouvrirAccueil) "accueil" else "jouer"))
        val tuiles = listOf(
            Pair("chiffre", intArrayOf(R.id.t1, R.id.t1_carte, R.id.t1_icone_fond, R.id.t1_icone, R.id.t1_nom, R.id.t1_etat, R.id.t1_etat_fond, R.id.t1_etat_texte)),
            Pair("quiz", intArrayOf(R.id.t2, R.id.t2_carte, R.id.t2_icone_fond, R.id.t2_icone, R.id.t2_nom, R.id.t2_etat, R.id.t2_etat_fond, R.id.t2_etat_texte)),
        )
        for ((i, tu) in tuiles.withIndex()) {
            val jeu = tu.first
            val ids = tu.second
            val montree = quels == "les_deux" || quels == jeu
            v.visible(ids[0], montree)
            if (!montree) continue
            val fait = if (jeu == "chiffre") chiffreFait else quizFait
            v.setImageViewResource(ids[1], tuile())
            v.teinte(ids[1], st.jeu("tuile_$jeu", 0x163D7BFF))
            v.teinte(ids[2], st.jeu("fond_$jeu", 0xFF3D7BFF))
            v.setInt(ids[3], "setColorFilter", st.jeu("encre_$jeu", 0xFFFFFFFF))
            v.texte(ids[4], texte(jeu), if (g) 15f else if (taille == "petit") 12f else 13f, st.texte)
            if (fait) {
                val resultat = if (jeu == "chiffre") texte("points").replace("{n}", j.optInt("points").toString())
                else if (j.optBoolean("quiz_juste")) texte("juste") else texte("faux")
                val couleur = j.optJSONObject("couleur_$jeu")?.optLong(mode, 0xFF12A37F)?.toInt() ?: 0xFF12A37F.toInt()
                val coche = jeu == "chiffre" || j.optBoolean("quiz_juste")
                v.pastille(ids[5], ids[6], ids[7], if (coche) "✓ $resultat" else resultat, if (taille == "petit") 10.5f else 11.5f, null, couleur)
            } else {
                v.pastille(ids[5], ids[6], ids[7], texte("a_jouer"), if (g) 11f else 10.5f, st.aJouer, st.surAJouer)
            }
            v.setOnClickPendingIntent(ids[0], lien(if (ouvrirAccueil) "accueil" else "jeu/$i"))
            if (g) {
                // Sous le nom : la question du Juste Chiffre du jour (jamais la réponse), ou ce que propose le jeu.
                val question = if (jeu == "chiffre" && duJour) j.optString("question", "") else ""
                v.texte(if (i == 0) R.id.t1_sous else R.id.t2_sous,
                    question.ifEmpty { texte(if (jeu == "chiffre") "chiffre_sous" else "quiz_sous") }, 12f, st.discret)
            }
        }
        if (g) {
            val avecSerie = montre("serie")
            v.visible(R.id.serie_bloc, avecSerie)
            if (avecSerie) {
                v.teinte(R.id.serie_rond, avecAlpha(if (s > 0) st.serie else st.discret, if (mode == "couleur") 0.24f else 0.15f))
                v.setInt(R.id.serie_grande_flamme, "setColorFilter", if (s > 0) st.serie else st.discret)
                val record = d.optInt("record", 0)
                if (s > 0) {
                    v.texte(R.id.serie_texte, if (s == 1) texte("jour1") else texte("jours").replace("{n}", s.toString()), 19f, st.texte)
                    v.visible(R.id.serie_record, record > 1)
                    v.texte(R.id.serie_record, texte("record").replace("{n}", record.toString()), 12f, st.discret)
                } else {
                    v.texte(R.id.serie_texte, texte("lancer"), 14f, st.texte)
                    v.visible(R.id.serie_record, false)
                }
            }
        }
        if (taille != "petit") {
            // Prochain élément du tableau périodique et sa barre d'atomes.
            val tb = d.optJSONObject("tableau")
            val avec = tb != null && montre("tableau")
            v.visible(R.id.tableau_bloc, avec)
            if (avec && tb != null) {
                val prix = tb.optInt("prix", 1).coerceAtLeast(1)
                val atomes = tb.optInt("atomes")
                val couleur = tb.optLong("couleur", 0xFF5B4CF0).toInt()
                v.setImageViewResource(R.id.element_fond, R.drawable.nw_carre)
                v.teinte(R.id.element_fond, if (mode == "couleur") 0x38FFFFFF else couleur)
                v.texte(R.id.element_symbole, tb.optString("symbole"), if (g) 19f else 12f, Color.WHITE)
                if (g) v.texte(R.id.element_z, tb.optInt("z").toString(), 8.5f, 0xD9FFFFFF.toInt())
                v.texte(R.id.tableau_texte, texte("prochain").replace("{nom}", tb.optString("nom")), if (g) 14f else 11.5f, st.texte)
                val encore = texte("encore").replace("{n}", (prix - atomes).coerceAtLeast(0).toString())
                v.texte(R.id.tableau_compte,
                    if (g) texte("elements").replace("{n}", tb.optInt("gagnes").toString()) + "  ·  " + encore else encore,
                    if (g) 11.5f else 11f, st.discret)
                val lBarre = largeur - (if (g) 32f + 46f + 12f else 28f + 28f + 9f)
                v.setImageViewBitmap(R.id.barre, barre(lBarre, if (g) 8f else 6f, atomes.toFloat() / prix, st.piste, if (mode == "couleur") Color.WHITE else couleur))
                v.setOnClickPendingIntent(R.id.tableau_bloc, lien(if (ouvrirAccueil) "accueil" else "tableau"))
            }
        }
        return v
    }

    // ----------------------------------------------------------------- couleurs

    private fun avecAlpha(c: Int, a: Float) = Color.argb((a * Color.alpha(c)).toInt(), Color.red(c), Color.green(c), Color.blue(c))
}
