--[[
    Knox Forge - Distribution du butin (server)

    Sans cela, un minerai Knox Forge n'existe que si on l'a mine soi-meme et le
    carnet que si on demarre une partie neuve. Le monde ne raconte alors rien du
    mod : personne ne tombe dessus par hasard. On greffe donc quelques entrees
    dans les listes vanilla les plus proches, a des poids faibles — le minage
    doit rester la vraie source.
]]

require "Items/ProceduralDistributions"

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Distributions = {}

-- Poids de reference dans ces listes : 8 = courant, 4 = regulier, 1 = rare.
local ADDITIONS = {
    -- L'usine a outils travaille le metal brut : minerai et lingots y sont chez eux.
    ToolFactoryIngots = {
        { "KF_IronOre", 6 }, { "KF_CopperOre", 4 }, { "KF_TinOre", 3 },
        { "KF_Coal", 6 }, { "KF_TinIngot", 2 }, { "KF_BronzeIngot", 1 },
    },
    ToolFactoryBarStock = {
        { "KF_BronzeBar", 2 }, { "KF_BronzeBarHalf", 3 },
    },
    -- Caisses et etabli de forgeron : matiere premiere et documentation.
    CrateBlacksmithing = {
        { "KF_IronOre", 4 }, { "KF_CopperOre", 3 }, { "KF_Coal", 6 },
        { "KF_SulfurChunk", 2 }, { "KF_Handbook", 4 },
    },
    WildWestBlacksmith = {
        { "KF_IronOre", 4 }, { "KF_Coal", 5 }, { "KF_Handbook", 3 },
    },
    ToolStoreMetalwork = {
        { "KF_IronOre", 2 }, { "KF_CopperOre", 2 }, { "KF_Handbook", 3 },
    },
    CrateMetalwork = {
        { "KF_IronOre", 3 }, { "KF_CopperOre", 2 }, { "KF_Coal", 4 },
    },
    GarageMetalwork = {
        { "KF_CopperOre", 2 }, { "KF_Coal", 3 }, { "KF_Handbook", 2 },
    },
    MetalWorkerTools = {
        { "KF_Handbook", 3 },
    },
    -- Les rayons livres : c'est la qu'on cherche un manuel quand on en veut un.
    ToolStoreBooks = {
        { "KF_Handbook", 4 },
    },
    CampingStoreBooks = {
        { "KF_Handbook", 2 },
    },
}


local function inject()
    local list = ProceduralDistributions and ProceduralDistributions.list
    if list == nil then
        print("[KnoxForge] Distributions : ProceduralDistributions absent.")
        return
    end

    local added, skipped = 0, {}
    for listName, entries in pairs(ADDITIONS) do
        local target = list[listName]
        if target == nil or target.items == nil then
            skipped[#skipped + 1] = listName
        else
            for _, entry in ipairs(entries) do
                table.insert(target.items, entry[1])
                table.insert(target.items, entry[2])
                added = added + 1
            end
        end
    end

    print(string.format("[KnoxForge] Distributions : %d entrees ajoutees.", added))
    if #skipped > 0 then
        -- Une liste vanilla renommee entre deux versions doit se voir dans le
        -- log, pas disparaitre en silence.
        print("[KnoxForge] Distributions : listes introuvables -> " .. table.concat(skipped, ", "))
    end
end

KnoxForge.Distributions.inject = inject

if Events.OnPreDistributionMerge then
    Events.OnPreDistributionMerge.Add(inject)
else
    inject()
end

return KnoxForge.Distributions
