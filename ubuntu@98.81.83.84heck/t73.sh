cd ~/scratch/olin-check; source ~/.forge_env
node live.mjs vulkan - out/p sunny.17.6@me sunny.3@me rainy.2@me rainy.3@me snowy.2@me snowy.3@me foggy.2@me foggy.3@me > out/p.log 2>&1
node dusk.mjs vulkan - out/d 'sunny.2>sunny.3' 'sunny.3>sunny.2' 'sunny.2>rainy.2' 'snowy.2>snowy.3' > out/d.log 2>&1
echo T73DONE >> out/d.log
