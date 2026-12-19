// Widgets de l'écran d'accueil NovaSTEM (planche 123, 19/12/2026).
//
// Ce fichier est copié dans le projet Android par .github/workflows/app.yml (le dossier android/ n'est pas
// gardé dans le dépôt : il est recréé à chaque compilation). Les données et les réglages viennent de l'appli
// (lib/fidelite/widgets_accueil.dart) : un seul texte JSON, clé « nw_donnees », gardé par le plugin home_widget.
// Ici, on ne fait que DESSINER (RemoteViews, le seul moyen de dessiner un widget Android) :
//  - 3 widgets : À la une (WidgetUne), Les 3 du jour (WidgetTrois), Le jeu du jour (WidgetJeu) ;
//  - 3 mises en page chacun, choisies selon la taille réelle du widget (petit 2×2, moyen 4×2, grand 4×4) ;
//  - réglages appliqués : thème (auto / clair / sombre / couleur), opacité du fond, coins, taille du texte,
//    éléments affichés, ce qu'ouvre un toucher.
// Sans l'appli, Android redessine les widgets toutes les 3 heures (updatePeriodMillis) : si le jour a changé,
// les widgets le montrent (nouvelle sélection, jeux « à jouer ») sans rien télécharger.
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
import android.graphics.RectF
import android.graphics.Shader
import android.net.Uri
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

/** « Les 3 du jour » : la sélection du jour, de 0/3 à 3/3. */
class WidgetTrois : WidgetNovaSTEM("trois")

/** « Le jeu du jour » : Juste Chiffre et quiz « Ce jour-là », et la série. */
class WidgetJeu : WidgetNovaSTEM("jeu")

/** Partie commune aux 3 widgets. */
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

/** Couleurs d'un widget, d'après le thème choisi. */
private class Couleurs(val fond: Int, val texte: Int, val discret: Int, val carte: Int, val bordure: Int, val orange: Int, val vert: Int)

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

    // Jour des données (l'appli les a-t-elle envoyées aujourd'hui ?)
    private val aujourdhui = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date())
    private val hier = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Calendar.getInstance().apply { add(Calendar.DAY_OF_YEAR, -1) }.time)
    private val jourDonnees = d?.optString("jour", "") ?: ""
    private val duJour = jourDonnees == aujourdhui

    private fun texte(cle: String, defaut: String = "") = t.optString(cle, defaut)

    private fun couleurs(accent: Int?, encre: Int?): Couleurs {
        val theme = r.optString("theme", "auto")
        val sombre = when (theme) {
            "clair" -> false
            "sombre" -> true
            else -> (ctx.resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES
        }
        if (theme == "couleur" && accent != null) {
            val e = encre ?: Color.WHITE
            return Couleurs(accent, e, avecAlpha(e, 0.78f), avecAlpha(e, 0.16f), avecAlpha(e, 0.30f), e, e)
        }
        return if (sombre) Couleurs(0xFF1A1A22.toInt(), 0xFFF2F1F6.toInt(), 0xFFA9A8B6.toInt(), 0xFF2A2A35.toInt(), 0xFF3A3A46.toInt(), 0xFFFF8A3D.toInt(), 0xFF3CC79F.toInt())
        else Couleurs(0xFFFFFFFF.toInt(), 0xFF17161F.toInt(), 0xFF5E5C6B.toInt(), 0xFFF2F1F6.toInt(), 0xFFDDDBE5.toInt(), 0xFFE8650A.toInt(), 0xFF0E8F6E.toInt())
    }

    fun dessiner(): RemoteViews = when (type) {
        "trois" -> dessinerTrois()
        "jeu" -> dessinerJeu()
        else -> dessinerUne()
    }

    // ------------------------------------------------------------------ outils

    // Mise en page selon le widget et la taille (noms écrits en entier : le « nettoyeur » R8 garde ainsi les fichiers).
    private fun mise(nom: String): Int = when (type) {
        "trois" -> when (nom) { "petit" -> R.layout.nw_trois_petit; "moyen" -> R.layout.nw_trois_moyen; else -> R.layout.nw_trois_grand }
        "jeu" -> when (nom) { "petit" -> R.layout.nw_jeu_petit; "moyen" -> R.layout.nw_jeu_moyen; else -> R.layout.nw_jeu_grand }
        else -> when (nom) { "petit" -> R.layout.nw_une_petit; "moyen" -> R.layout.nw_une_moyen; else -> R.layout.nw_une_grand }
    }

    private fun RemoteViews.texte(id: Int, valeur: CharSequence?, tailleSp: Float, couleur: Int) {
        setTextViewText(id, valeur ?: "")
        setTextViewTextSize(id, TypedValue.COMPLEX_UNIT_SP, tailleSp * echelle)
        setTextColor(id, couleur)
    }

    private fun RemoteViews.visible(id: Int, oui: Boolean) = setViewVisibility(id, if (oui) View.VISIBLE else View.GONE)

    private fun RemoteViews.teinte(id: Int, couleur: Int) {
        setInt(id, "setColorFilter", couleur or 0xFF000000.toInt())
        setInt(id, "setImageAlpha", Color.alpha(couleur))
    }

    /** Fond : forme aux coins choisis, couleur et opacité. */
    private fun RemoteViews.fond(c: Couleurs) {
        val forme = when (coins) { 0 -> R.drawable.nw_fond_0; 8 -> R.drawable.nw_fond_8; 24 -> R.drawable.nw_fond_24; else -> R.drawable.nw_fond_16 }
        setImageViewResource(R.id.fond, forme)
        setInt(R.id.fond, "setColorFilter", c.fond or 0xFF000000.toInt())
        setInt(R.id.fond, "setImageAlpha", (opacite * 255) / 100)
    }

    private fun lien(chemin: String) = HomeWidgetLaunchIntent.getActivity(ctx, MainActivity::class.java, Uri.parse("novastem://widget/$chemin"))

    /** En-tête : logo, nom du widget, série (flamme + nombre) ou petite information à droite. */
    private fun RemoteViews.entete(c: Couleurs, titre: String, info: String?, serie: Int) {
        texte(R.id.entete_titre, titre, 10.5f, c.discret)
        val avecSerie = serie > 0 && montre("serie")
        visible(R.id.serie_flamme, avecSerie)
        visible(R.id.serie_nombre, avecSerie)
        if (avecSerie) {
            texte(R.id.serie_nombre, serie.toString(), 12f, c.orange)
            setInt(R.id.serie_flamme, "setColorFilter", c.orange)
        }
        visible(R.id.entete_info, !info.isNullOrEmpty() && !avecSerie)
        if (!info.isNullOrEmpty()) texte(R.id.entete_info, info, 10.5f, c.discret)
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
        val c = couleurs(null, null)
        v.fond(c)
        v.visible(R.id.contenu, false)
        v.visible(R.id.vide, true)
        v.texte(R.id.vide, message, 13f, c.discret)
        v.setOnClickPendingIntent(R.id.racine, lien("accueil"))
        return v
    }

    /** Image d'une fiche, recadrée et arrondie (et assombrie en bas pour le petit format, sous le texte). */
    private fun image(chemin: String, largeurDp: Float, hauteurDp: Float, rayonDp: Float, degrade: Boolean): Bitmap? {
        if (chemin.isEmpty() || !File(chemin).exists()) return null
        var l = (largeurDp * densite).toInt().coerceAtLeast(16)
        var h = (hauteurDp * densite).toInt().coerceAtLeast(16)
        val max = 640f / maxOf(l, h)
        if (max < 1f) { l = (l * max).toInt(); h = (h * max).toInt() }
        val bornes = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(chemin, bornes)
        if (bornes.outWidth <= 0 || bornes.outHeight <= 0) return null
        var echantillon = 1
        while (bornes.outWidth / (echantillon * 2) >= l && bornes.outHeight / (echantillon * 2) >= h) echantillon *= 2
        val brute = BitmapFactory.decodeFile(chemin, BitmapFactory.Options().apply { inSampleSize = echantillon }) ?: return null
        val sortie = Bitmap.createBitmap(l, h, Bitmap.Config.ARGB_8888)
        val toile = Canvas(sortie)
        // Recadrage « centre » : l'image remplit tout le cadre sans être déformée.
        val e = maxOf(l.toFloat() / brute.width, h.toFloat() / brute.height)
        val m = Matrix().apply {
            setScale(e, e)
            postTranslate((l - brute.width * e) / 2f, (h - brute.height * e) / 2f)
        }
        val shader = BitmapShader(brute, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP).apply { setLocalMatrix(m) }
        val pinceau = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG).apply { this.shader = shader }
        val rayon = rayonDp * densite * (l.toFloat() / (largeurDp * densite))
        val cadre = RectF(0f, 0f, l.toFloat(), h.toFloat())
        toile.drawRoundRect(cadre, rayon, rayon, pinceau)
        if (degrade) {
            val voile = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                this.shader = LinearGradient(0f, h * 0.25f, 0f, h.toFloat(), 0x00000000, 0xD9000000.toInt(), Shader.TileMode.CLAMP)
            }
            toile.drawRoundRect(cadre, rayon, rayon, voile)
        }
        if (brute != sortie) brute.recycle()
        return sortie
    }

    // ---------------------------------------------------------------- À la une

    private fun dessinerUne(): RemoteViews {
        if (d == null) return attente(texte("vide", ctx.getString(R.string.nw_vide)))
        val fiches = d.optJSONArray("une") ?: JSONArray()
        if (fiches.length() == 0) return attente(texte("aucune", ctx.getString(R.string.nw_vide)))
        val f = fiches.getJSONObject(0)
        val accent = f.optLong("couleur", 0xFF5B4CF0).toInt()
        val c = couleurs(accent, f.optLong("encre", 0xFFFFFFFF).toInt())
        val v = RemoteViews(ctx.packageName, mise(taille))
        v.fond(c)
        v.visible(R.id.vide, false)
        val chemin = if (montre("image")) f.optString("image", "") else ""
        val id = f.optString("id")
        val ouvrir = if (ouvrirAccueil) lien("accueil") else lien("fiche/$id")
        v.setOnClickPendingIntent(R.id.racine, ouvrir)
        v.entete(c, texte("une", ctx.getString(R.string.nw_nom_une)), maj(), 0)
        when (taille) {
            "petit" -> {
                val img = image(chemin, largeur.toFloat(), hauteur.toFloat(), coins.toFloat(), degrade = true)
                v.visible(R.id.image, img != null)
                // Sur la photo assombrie, le texte est blanc (lisible quel que soit le thème).
                val sur = if (img != null) Color.WHITE else c.texte
                if (img != null) {
                    v.setImageViewBitmap(R.id.image, img)
                    v.texte(R.id.entete_titre, texte("une", ctx.getString(R.string.nw_nom_une)), 10.5f, 0xE6FFFFFF.toInt())
                    v.texte(R.id.entete_info, maj(), 10.5f, 0xCCFFFFFF.toInt())
                }
                v.visible(R.id.etoiles, montre("etoiles"))
                v.texte(R.id.etoiles, etoiles(f.optInt("importance"), if (img != null) 0x66FFFFFF else c.bordure), 12f, sur)
                v.texte(R.id.titre, f.optString("titre"), 14f, sur)
            }
            "moyen" -> {
                val hImg = hauteur - 24f
                val lImg = (largeur - 36f) * 0.8f / 2.3f
                val img = image(chemin, lImg, hImg, minOf(coins, 14).toFloat().coerceAtLeast(6f), degrade = false)
                v.visible(R.id.image, img != null)
                if (img != null) v.setImageViewBitmap(R.id.image, img)
                v.texte(R.id.famille, f.optString("famille"), 11.5f, if (r.optString("theme") == "couleur") c.discret else accentLisible(accent, c))
                v.texte(R.id.titre, f.optString("titre"), 15f, c.texte)
                v.visible(R.id.etoiles, montre("etoiles"))
                v.texte(R.id.etoiles, etoiles(f.optInt("importance"), c.bordure), 12f, c.texte)
                v.visible(R.id.source, montre("source"))
                v.texte(R.id.source, f.optString("source"), 11.5f, c.discret)
            }
            else -> {
                val hImg = (hauteur - 200f).coerceIn(70f, 260f)
                val img = image(chemin, largeur - 28f, hImg, minOf(coins, 14).toFloat().coerceAtLeast(6f), degrade = false)
                v.visible(R.id.image, img != null)
                v.visible(R.id.cale, img == null)
                if (img != null) v.setImageViewBitmap(R.id.image, img)
                v.texte(R.id.famille, f.optString("famille"), 12f, if (r.optString("theme") == "couleur") c.discret else accentLisible(accent, c))
                v.texte(R.id.titre, f.optString("titre"), 17f, c.texte)
                v.visible(R.id.etoiles, montre("etoiles"))
                v.texte(R.id.etoiles, etoiles(f.optInt("importance"), c.bordure), 13f, c.texte)
                v.visible(R.id.source, montre("source"))
                v.texte(R.id.source, f.optString("source"), 12f, c.discret)
                // Deux autres fiches importantes, chacune ouvre sa fiche.
                v.setInt(R.id.trait, "setColorFilter", c.bordure)
                val lignes = listOf(Triple(R.id.aussi1, R.id.aussi1_rond, R.id.aussi1_titre), Triple(R.id.aussi2, R.id.aussi2_rond, R.id.aussi2_titre))
                v.visible(R.id.aussi, fiches.length() > 1)
                for ((i, ids) in lignes.withIndex()) {
                    val autre = if (fiches.length() > i + 1) fiches.getJSONObject(i + 1) else null
                    v.visible(ids.first, autre != null)
                    if (autre == null) continue
                    v.setInt(ids.second, "setColorFilter", if (r.optString("theme") == "couleur") c.texte else autre.optLong("couleur").toInt())
                    v.texte(ids.third, autre.optString("titre"), 13f, c.texte)
                    v.setOnClickPendingIntent(ids.first, if (ouvrirAccueil) lien("accueil") else lien("fiche/${autre.optString("id")}"))
                }
            }
        }
        return v
    }

    /** Couleur du domaine, assez foncée (thème clair) ou claire (thème sombre) pour être lue sur le fond. */
    private fun accentLisible(accent: Int, c: Couleurs): Int {
        val fondSombre = luminance(c.fond) < 0.5
        val l = luminance(accent)
        return when {
            fondSombre && l < 0.45 -> melange(accent, Color.WHITE, 0.45f)
            !fondSombre && l > 0.55 -> melange(accent, Color.BLACK, 0.35f)
            else -> accent
        }
    }

    // ----------------------------------------------------------- Les 3 du jour

    private fun dessinerTrois(): RemoteViews {
        if (d == null) return attente(texte("vide", ctx.getString(R.string.nw_vide)))
        val fiches = d.optJSONArray("trois") ?: JSONArray()
        val n = fiches.length().coerceAtMost(3)
        val lues = (0 until n).count { fiches.getJSONObject(it).optBoolean("lue") }
        val prochaine = (0 until n).firstOrNull { !fiches.getJSONObject(it).optBoolean("lue") }
        val accentFiche = prochaine?.let { fiches.getJSONObject(it) } ?: if (n > 0) fiches.getJSONObject(0) else null
        val c = couleurs(accentFiche?.optLong("couleur", 0xFF5B4CF0)?.toInt() ?: 0xFF5B4CF0.toInt(),
            accentFiche?.optLong("encre", 0xFFFFFFFF)?.toInt())
        val v = RemoteViews(ctx.packageName, mise(taille))
        v.fond(c)
        v.visible(R.id.vide, false)
        val nouveauJour = !duJour || n == 0
        val fini = !nouveauJour && lues >= n
        val compte = if (nouveauJour) "0/3" else "$lues/$n"
        v.entete(c, texte("trois", ctx.getString(R.string.nw_nom_trois)), if (taille == "moyen") compte else null, if (taille == "petit") 0 else serie())
        v.setOnClickPendingIntent(R.id.racine, if (ouvrirAccueil) lien("accueil") else lien("trois/${prochaine ?: 0}"))
        // Barre de progression en 3 segments.
        val segments = listOf(R.id.seg1, R.id.seg2, R.id.seg3)
        for ((i, s) in segments.withIndex()) {
            val plein = !nouveauJour && i < n && fiches.getJSONObject(i).optBoolean("lue")
            v.teinte(s, if (plein) (if (fini) c.vert else c.orange) else c.carte)
        }
        v.visible(R.id.trois_compte, taille != "moyen")
        if (taille != "moyen") v.texte(R.id.trois_compte, compte, if (taille == "petit") 30f else 34f, c.texte)
        // Message : nouvelle journée, « Tu es à jour ✓ », ou la suivante.
        val message = when {
            nouveauJour -> texte("nouveau")
            fini -> texte("a_jour")
            else -> null
        }
        if (taille == "petit") {
            val f = prochaine?.let { fiches.getJSONObject(it) }
            v.texte(R.id.message, message ?: (texte("suivante") + " · " + (f?.optString("titre") ?: "")), 13f,
                if (fini) c.vert else c.texte)
            return v
        }
        v.visible(R.id.message, message != null)
        if (message != null) v.texte(R.id.message, message, 13f, if (fini) c.vert else c.discret)
        val lignes = listOf(R.id.l1, R.id.l2, R.id.l3)
        val ronds = listOf(R.id.l1_rond, R.id.l2_rond, R.id.l3_rond)
        val titres = listOf(R.id.l1_titre, R.id.l2_titre, R.id.l3_titre)
        val coches = listOf(R.id.l1_coche, R.id.l2_coche, R.id.l3_coche)
        val familles = listOf(R.id.l1_famille, R.id.l2_famille, R.id.l3_famille)
        for (i in 0 until 3) {
            val f = if (!nouveauJour && i < n) fiches.getJSONObject(i) else null
            v.visible(lignes[i], f != null)
            if (f == null) continue
            val lue = f.optBoolean("lue")
            val couleurFamille = if (r.optString("theme") == "couleur") c.texte else f.optLong("couleur").toInt()
            v.setInt(ronds[i], "setColorFilter", couleurFamille)
            v.visible(coches[i], lue)
            if (lue) v.setInt(coches[i], "setColorFilter", c.vert)
            v.texte(titres[i], f.optString("titre"), if (taille == "grand") 14f else 13f, if (lue) c.discret else c.texte)
            if (taille == "grand") {
                v.texte(familles[i], f.optString("famille"), 11f, if (r.optString("theme") == "couleur") c.discret else accentLisible(f.optLong("couleur").toInt(), c))
            }
            v.setOnClickPendingIntent(lignes[i], if (ouvrirAccueil) lien("accueil") else lien("trois/$i"))
        }
        if (taille == "grand") for (carte in listOf(R.id.l1_carte, R.id.l2_carte, R.id.l3_carte)) v.teinte(carte, c.carte)
        return v
    }

    // ---------------------------------------------------------- Le jeu du jour

    private fun dessinerJeu(): RemoteViews {
        if (d == null) return attente(texte("vide", ctx.getString(R.string.nw_vide)))
        val j = d.optJSONObject("jeu") ?: JSONObject()
        val c = couleurs(0xFF5B4CF0.toInt(), Color.WHITE)
        val v = RemoteViews(ctx.packageName, mise(taille))
        v.fond(c)
        v.visible(R.id.vide, false)
        val quels = r.optString("jeux", "les_deux")
        val chiffreFait = duJour && j.optBoolean("chiffre_fait")
        val quizFait = duJour && j.optBoolean("quiz_fait")
        val s = serie()
        v.entete(c, texte("jeu", ctx.getString(R.string.nw_nom_jeu)), null, if (taille == "grand") 0 else s)
        v.setOnClickPendingIntent(R.id.racine, lien(if (ouvrirAccueil) "accueil" else if (quels == "quiz") "jeu/1" else if (quels == "chiffre" || !chiffreFait) "jeu/0" else "jeu/1"))
        val tuiles = listOf(
            Pair("chiffre", intArrayOf(R.id.t1, R.id.t1_icone, R.id.t1_nom, R.id.t1_etat, R.id.t1_carte)),
            Pair("quiz", intArrayOf(R.id.t2, R.id.t2_icone, R.id.t2_nom, R.id.t2_etat, R.id.t2_carte)),
        )
        for ((i, tu) in tuiles.withIndex()) {
            val jeu = tu.first
            val ids = tu.second
            val montree = quels == "les_deux" || quels == jeu
            v.visible(ids[0], montree)
            if (!montree) continue
            val fait = if (jeu == "chiffre") chiffreFait else quizFait
            val etat = when {
                !fait -> texte("a_jouer")
                jeu == "chiffre" -> texte("points").replace("{n}", j.optInt("points").toString())
                j.optBoolean("quiz_juste") -> texte("juste")
                else -> texte("faux")
            }
            v.teinte(ids[4], c.carte)
            v.setInt(ids[1], "setColorFilter", if (fait) c.vert else c.orange)
            v.setImageViewResource(ids[1], if (fait) R.drawable.nw_coche else if (jeu == "chiffre") R.drawable.nw_regle else R.drawable.nw_quiz)
            v.texte(ids[2], texte(jeu), if (taille == "petit") 12.5f else 13f, c.texte)
            v.texte(ids[3], etat, 12f, if (fait) c.vert else c.orange)
            v.setOnClickPendingIntent(ids[0], lien(if (ouvrirAccueil) "accueil" else "jeu/$i"))
        }
        if (taille == "grand") {
            // Question du Juste Chiffre du jour (jamais la réponse) et série en bas.
            val question = if (duJour && quels != "quiz") j.optString("question", "") else ""
            v.visible(R.id.question_bloc, question.isNotEmpty())
            if (question.isNotEmpty()) {
                v.texte(R.id.question_numero, texte("defi").replace("{n}", j.optInt("numero").toString()), 11f, c.discret)
                v.texte(R.id.question, question, 16f, c.texte)
            }
            val avecSerie = s > 0 && montre("serie")
            v.visible(R.id.serie_bloc, avecSerie)
            if (avecSerie) {
                v.setInt(R.id.serie_grande_flamme, "setColorFilter", c.orange)
                v.texte(R.id.serie_texte, if (s == 1) texte("jour1") else texte("jours").replace("{n}", s.toString()), 13f, c.texte)
            }
        }
        return v
    }

    // ----------------------------------------------------------------- couleurs

    private fun avecAlpha(c: Int, a: Float) = Color.argb((a * 255).toInt(), Color.red(c), Color.green(c), Color.blue(c))

    private fun melange(a: Int, b: Int, x: Float) = Color.rgb(
        (Color.red(a) * (1 - x) + Color.red(b) * x).toInt(),
        (Color.green(a) * (1 - x) + Color.green(b) * x).toInt(),
        (Color.blue(a) * (1 - x) + Color.blue(b) * x).toInt())

    private fun luminance(c: Int) = (0.299 * Color.red(c) + 0.587 * Color.green(c) + 0.114 * Color.blue(c)) / 255.0
}
